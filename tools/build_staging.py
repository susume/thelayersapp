"""Create a local staging copy of the real dashboard outside the deployed site."""
import argparse
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = 'layers-guard-staging'
DATABASE = 'https://layers-guard-staging-default-rtdb.asia-southeast1.firebasedatabase.app'


def build(dest, config=None):
    dest = dest.resolve()
    if dest.is_relative_to(ROOT) or dest.exists():
        raise ValueError('Choose a new output directory outside the website')
    key = 'demo-key'
    if config:
        data = json.loads(config.read_text(encoding='utf8'))
        info = data['project_info']
        if info.get('project_id') != PROJECT or info.get('firebase_url') != DATABASE:
            raise ValueError('Expected the staging project and database')
        key = next(c for c in data['client'] if
                   c['client_info']['android_client_info']['package_name']=='com.layersguard')['api_key'][0]['current_key']
        if not key.startswith('AIza') or not key.replace('_','').replace('-','').isalnum():
            raise ValueError('Invalid SDK configuration')
    source = (ROOT/'dashboard.html').read_text(encoding='utf8')
    start = source.index('    const firebaseConfig = {')
    end = source.index('    const app = initializeApp',start)
    public = dict(projectId=PROJECT,databaseURL=DATABASE,authDomain=PROJECT+'.firebaseapp.com',apiKey=key)
    source = source[:start]+"""
    import {stagingParent, mountPairing} from './staging-pairing.mjs';
    if (location.hostname !== '127.0.0.1') throw Error('Loopback staging only');
    const firebaseConfig = """ + json.dumps(public) + ';\n' + source[end:]
    if not config:
        source = source.replace('getAuth, signInWithEmailAndPassword','connectAuthEmulator, getAuth, signInWithEmailAndPassword')
        source = source.replace('getDatabase, ref,','connectDatabaseEmulator, getDatabase, ref,')
        source = source.replace('const app = initializeApp(firebaseConfig);',"""
    const app = initializeApp({...firebaseConfig,projectId:'demo-pairing',
      databaseURL:'https://demo-pairing.firebaseio.com',authDomain:'demo-pairing.firebaseapp.com'});""")
        source = source.replace('const db = getDatabase(app);',"""const db = getDatabase(app);
    connectAuthEmulator(auth,'http://127.0.0.1:9099');
    connectDatabaseEmulator(db,'127.0.0.1',9104);""")
    source = source.replace('const guardPaused = true;', 'const guardPaused = false;')
    source = source.replace('layers-classroom-794f6.cloudfunctions.net','layers-guard-staging.cloudfunctions.net')
    source = source.replace('https://license.thelayersapp.com/validate','/disabled')
    source = source.replace('<section id="screenSetup"', '<section id="secureSetup" class="screen auth-screen"><div class="auth-box" id="secureBox"></div></section>\n  <section id="screenSetup"')
    source = source.replace('    function startPairing() {', """
    document.getElementById('settingsPairForm').style.display = 'none';
    const stageParent = () => stagingParent({
      config:firebaseConfig, auth, timestamp:serverTimestamp,
      read:async path => (await get(ref(db,path))).val(),
      write:(path,value) => set(ref(db,path),value),
      patch:(path,value) => update(ref(db,path),value)
    });
    function startPairing() {
      detachListeners();
      showScreen('secureSetup');
      const session = currentUser;
      const parent = stageParent();
      mountPairing(document.getElementById('secureBox'), parent, async id => {
        if (currentUser !== session) throw Error('Session changed');
        const result = await runTransaction(ref(db, firebasePath(USERS_ROOT,session.uid,'devices')),
          list => [...new Set([...normaliseFirebaseArray(list),id])]);
        if (!result.committed || currentUser !== session) throw Error('Save interrupted');
        devices = normaliseFirebaseArray(result.snapshot.val());
        currentDeviceId = id;
        showScreen('screenDashboard');
        attachListeners();
      }, () => {
        if (currentUser !== session) return;
        if (!currentDeviceId) return signOut(auth);
        showScreen('screenDashboard');
        attachListeners();
      });
    }
    function disabledLegacyPairing() {""")
    source = source.replace('await remove(ref(db, firebasePath(GUARD_ROOT, currentDeviceId)));', '''const selected = currentDeviceId, session = currentUser;
            await stageParent().revoke(selected);
            if (currentUser !== session || currentDeviceId !== selected) return;''')
    source = source.replace('<h1 data-i18n="auth_title">','<strong>Guard staging · Synthetic users only</strong><h1 data-i18n="auth_title">')
    if not all(token in source for token in ('const guardPaused = false;', 'await stageParent().revoke(selected)', 'id="secureSetup"', 'import {stagingParent', 'id="guardSignIn"')):
        raise ValueError('Incomplete staging integration')
    if 'layers-classroom-' in source or 'const guardPaused = true;' in source or 'mountPairing(document' not in source:
        raise ValueError('Unexpected dashboard template')
    if not config and not all(token in source for token in (
            "projectId:'demo-pairing'", "connectAuthEmulator(auth,'http://127.0.0.1:9099')",
            "connectDatabaseEmulator(db,'127.0.0.1',9104)")):
        raise ValueError('Both local emulator connections are required')
    dest.mkdir(parents=True)
    (dest/'dashboard.html').write_text(source,encoding='utf8')
    shutil.copy(ROOT/'src/staging-pairing.mjs', dest)
    (dest/'assets').mkdir()
    for name in ('tokens.css','dashboard-theme.css','favicon.svg'):
        shutil.copy(ROOT/'assets'/name,dest/'assets')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--config',type=Path)
    mode.add_argument('--emulator',action='store_true')
    args=parser.parse_args()
    build(args.output,args.config)

