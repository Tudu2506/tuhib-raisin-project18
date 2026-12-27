import test from 'node:test';
import assert from 'node:assert/strict';
import { ApiFailure, requestJson } from '../src/api.ts';

test('requestJson returns parsed JSON on 200', async () => {
  const data = await requestJson('/api/health', {}, async () => new Response(JSON.stringify({ status: 'ok' }), { status: 200 }));
  assert.equal(data.status, 'ok');
});

test('requestJson exposes validation details on HTTP 422', async () => {
  await assert.rejects(
    () => requestJson('/api/raisin-classify', {}, async () =>
      new Response(JSON.stringify({ message: 'Chưa hợp lệ', errors: ['Dòng 1: lỗi A'] }), { status: 422 }),
    ),
    err => err instanceof ApiFailure && err.status === 422 && err.details[0] === 'Dòng 1: lỗi A',
  );
});
