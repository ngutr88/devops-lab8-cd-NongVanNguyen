const express = require('express');
const os = require('node:os');
const app = express();

app.get('/', (req, res) => {
  res.json({
    message: 'DevOps Lab 8 - CD Pipeline',
    version: '2.0.0',
    env: process.env.NODE_ENV || 'development',
    timestamp: new Date().toISOString(),
    host: os.hostname(),
  });
});

app.get('/health', (req, res) => {
  res.json({ status: 'OK', uptime: process.uptime() });
});

if (require.main === module) {
  const port = process.env.PORT || 3000;
  app.listen(port, '0.0.0.0', () => console.log(`App running on :${port}`));
}

module.exports = app;
