const fs = require('fs');
const path = require('path');

const directory = path.resolve('lighthouse-reports');

const reports = fs
  .readdirSync(directory)
  .filter(name => name.endsWith('.report.json'))
  .sort();

const rows = reports.map(filename => {
  const report = JSON.parse(
    fs.readFileSync(
      path.join(directory, filename),
      'utf8',
    ),
  );

  const score = category =>
    Math.round(
      report.categories[category].score * 100,
    );

  const metric = auditName => {
    const value =
      report.audits[auditName]?.numericValue;

    return Number.isFinite(value)
      ? Math.round(value)
      : null;
  };

  return {
    report: filename.replace('.report.json', ''),
    performance: score('performance'),
    accessibility: score('accessibility'),
    bestPractices: score('best-practices'),
    seo: score('seo'),
    fcp: metric('first-contentful-paint'),
    lcp: metric('largest-contentful-paint'),
    cls:
      report.audits['cumulative-layout-shift']
        ?.numericValue ?? null,
    tbt: metric('total-blocking-time'),
  };
});

const pad = (value, width) =>
  String(value ?? '-').padEnd(width);

console.log(
  [
    pad('Report', 34),
    pad('Perf', 7),
    pad('A11y', 7),
    pad('Best', 7),
    pad('SEO', 6),
    pad('FCP', 8),
    pad('LCP', 8),
    pad('CLS', 8),
    pad('TBT', 8),
  ].join(''),
);

console.log('-'.repeat(93));

for (const row of rows) {
  console.log(
    [
      pad(row.report, 34),
      pad(row.performance, 7),
      pad(row.accessibility, 7),
      pad(row.bestPractices, 7),
      pad(row.seo, 6),
      pad(`${row.fcp}ms`, 8),
      pad(`${row.lcp}ms`, 8),
      pad(
        row.cls === null
          ? '-'
          : row.cls.toFixed(3),
        8,
      ),
      pad(`${row.tbt}ms`, 8),
    ].join(''),
  );
}
