/** Staging-only enrollment. The SDK uses the currently signed-in parent.
 * Device IDs are random, never migrated from shared Firebase.
 */
export const projectId = 'layers-guard-staging';
export const databaseURL = 'https://layers-guard-staging-default-rtdb.asia-southeast1.firebasedatabase.app';

export function stagingParent({config, auth, read, write, patch, timestamp}) {
  if (config.projectId !== projectId || config.databaseURL !== databaseURL ||
      config.authDomain !== projectId + '.firebaseapp.com') throw Error('Wrong staging configuration');
  const user = auth.currentUser;
  if (!user || user.isAnonymous || !user.providerData.some(p => p.providerId === 'password')) {
    throw Error('Sign in to the staging parent account');
  }
  const uid = user.uid;
  const current = () => {
    if (auth.currentUser !== user) throw Error('Parent session changed');
  };
  const binding = id => {
    current();
    if (!/^[a-f0-9]{32}$/.test(id)) throw Error('Invalid invitation');
    return 'guard_private/devices/' + id;
  };
  const inspect = async id => {
    const data = await read(binding(id));
    current();
    if (!data || data.owner !== uid || data.revoked) throw Error('Invitation unavailable');
    return data;
  };
  return {
    async issue() {
      const id = Array.from(crypto.getRandomValues(new Uint8Array(16)),
        n => n.toString(16).padStart(2,'0')).join('');
      await write(binding(id), {owner:uid,created:timestamp(),enabled:false});
      current();
      return id;
    },
    inspect,
    async approve(id, expectedChild) {
      const pending = await inspect(id);
      if (!expectedChild || expectedChild !== pending.child || expectedChild === uid) {
        throw Error('Check the child identifier on the device');
      }
      // The rules compare the submitted identity against the single winning claim.
      if (!pending.enabled) await patch(binding(id), {enabled:true, child:expectedChild});
      current();
      // Existing dashboard grouping and time pools expect this projection.
      // Authorization always uses the immutable binding, never these fields.
      await patch('guard/'+id+'/info', {parent_auth_uid:uid, paired:true});
      current();
    },
    async revoke(id) {
      await patch(binding(id), {enabled:false,revoked:true});
      current();
    }
  };
}

// Mounted only in the loopback staging build. Keep the legacy QR forms inert.
export function mountPairing(box, parent, onApproved, onCancel) {
  box.innerHTML = `<h1>Pair a test device</h1>
    <p>Enter this invitation on the child device within five minutes.</p>
    <input class="input" aria-label="Invitation" readonly>
    <p>Enter the identifier displayed on that device to confirm it.</p>
    <input class="input" aria-label="Child identifier" autocomplete="off">
    <button class="btn btn-primary" disabled>Approve device</button>
    <button class="btn btn-outline">Cancel invitation</button>
    <p role="status"></p>`;
  const [code, identity] = box.querySelectorAll('input');
  const [approve, cancel] = box.querySelectorAll('button');
  const status = box.querySelector('[role=status]');
  let approved = false;
  cancel.disabled = true;
  parent.issue().then(id => {
    code.value = id;
    approve.disabled = cancel.disabled = false;
  }).catch(() => {
    status.textContent = 'Invitation unavailable. Check the staging account and database rules.';
    cancel.disabled = false;
  });
  approve.onclick = async () => {
    approve.disabled = cancel.disabled = true;
    try {
      if (!approved) await parent.approve(code.value, identity.value.trim());
      approved = true;
      await onApproved(code.value);
    } catch {
      status.textContent = approved ? 'Save failed. Retry or cancel to revoke.' : 'Check the identifier and expiry.';
    } finally { approve.disabled = cancel.disabled = false; }
  };
  cancel.onclick = async () => {
    approve.disabled = cancel.disabled = true;
    try {
      if (code.value) await parent.revoke(code.value);
      await onCancel();
    } catch {
      status.textContent = 'Revocation not confirmed. Retry when online.';
      cancel.disabled = false;
    }
  };
}
