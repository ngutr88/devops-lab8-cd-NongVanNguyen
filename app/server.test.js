const { test } = require('node:test');
const assert = require('node:assert/strict');
const app = require('./server');

test('HTTP routes return application metadata, health and 404', async () => {
  const server = app.listen(0, '127.0.0.1');
  await new Promise(resolve => server.once('listening', resolve));
  try {
    const base = `http://127.0.0.1:${server.address().port}`;
    const response = await fetch(base);
    assert.equal(response.status, 200);
    const body = await response.json();
    assert.equal(body.version, '2.0.0');
    assert.ok(body.host);
    assert.ok(Number.isFinite(Date.parse(body.timestamp)));
    const health = await fetch(`${base}/health`);
    assert.equal(health.status, 200);
    const status = await health.json();
    assert.equal(status.status, 'OK');
    assert.ok(status.uptime >= 0);
    assert.equal((await fetch(`${base}/missing`)).status, 404);
  } finally {
    await new Promise(resolve => server.close(resolve));
  }
});
