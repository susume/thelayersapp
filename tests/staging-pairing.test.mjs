import test from 'node:test';
import assert from 'node:assert/strict';
import {stagingParent, projectId, databaseURL} from '../src/staging-pairing.mjs';

function harness() {
  const auth = {currentUser:{uid:'owner', isAnonymous:false, providerData:[{providerId:'password'}]}};
  const config = {projectId, databaseURL, authDomain:projectId+'.firebaseapp.com'};
  const records = new Map();
  const adapter = {auth, config, timestamp:()=>({'.sv':'timestamp'}),
    read:key=>records.get(key), write:(key,data)=>records.set(key,data),
    patch:(key,data)=>records.set(key,Object.assign(records.get(key)||{},data))};
  return {auth,config,adapter,records};
}

test('reject mixed environments, anonymous parents and stale sessions', async () => {
  for(const key of ['projectId','databaseURL','authDomain']){
    const {adapter,config}=harness();
    config[key]='layers-guard-production';
    assert.throws(()=>stagingParent(adapter));
  }
  const {auth,adapter,records}=harness();
  const parent=stagingParent(adapter);
  auth.currentUser={isAnonymous:true};
  assert.throws(()=>stagingParent(adapter));
  await assert.rejects(parent.issue());
  assert.equal(records.size,0);
});

test('the parent must confirm the exact winning identity before approval', async () => {
  const {adapter,records}=harness();
  const parent=stagingParent(adapter);
  const id=await parent.issue();
  assert.match(id,/^[a-f0-9]{32}$/);
  await assert.rejects(parent.inspect('pairing_codes'));
  const row=records.get('guard_private/devices/'+id);
  assert.equal(row.enabled,false);
  await assert.rejects(parent.approve(id,''));
  row.child='Windows';
  await assert.rejects(parent.approve(id,'Android'));
  assert.equal(row.enabled,false);
  await parent.approve(id,'Windows');
  assert.equal(row.enabled,true);
  assert.deepEqual(records.get('guard/'+id+'/info'),{parent_auth_uid:'owner',paired:true});
  await parent.revoke(id);
  assert.equal(row.enabled,false);
  assert.equal(row.revoked,true);
  await assert.rejects(parent.approve(id,'Windows'));
});
