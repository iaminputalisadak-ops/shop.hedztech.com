const https = require('https');
https.get('https://shop.hedztech.com/sitemap.xml', (res) => {
  let data = '';
  res.on('data', d => data += d);
  res.on('end', () => {
    const m = data.match(/\/product\//g);
    console.log(m ? m.length : 0);
  });
}).on('error', (e) => {
  console.log('ERR');
});
