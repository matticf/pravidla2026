const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + require('path').resolve('build/guide.html'), { waitUntil: 'load' });
  await p.pdf({ path: process.argv[2] || 'about/pdf/Pravidla-florbalu-2026-EN-CZ-vyukovy-prehled.pdf', format: 'A4', printBackground: true, preferCSSPageSize: true, outline: true, tagged: true,
    displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-family:Arial,Liberation Sans,sans-serif;font-size:7pt;color:#666;width:100%;padding:0 16mm 0 20mm;display:flex;justify-content:space-between"><span>Floorball Rules 2026 · Pravidla florbalu 2026 – EN/CZ</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>' });
  await b.close();
})();
