const { spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const baseUrl = 'http://127.0.0.1:8000';
const chromePath =
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

const pages = [
  ['index', '/index.html'],
  ['about', '/about.html'],
  ['services', '/services.html'],
  ['style-quiz', '/style-quiz.html'],
  ['consultation', '/consultation.html'],
  ['privacy', '/privacy.html'],
  ['pt-index', '/pt/index.html'],
  ['pt-sobre', '/pt/sobre.html'],
  ['pt-servicos', '/pt/servicos.html'],
  ['pt-quiz-de-estilo', '/pt/quiz-de-estilo.html'],
  ['pt-consulta', '/pt/consulta.html'],
  ['pt-privacidade', '/pt/privacidade.html'],
];

const modes = [
  {
    name: 'mobile',
    flags: [],
  },
  {
    name: 'desktop',
    flags: ['--preset=desktop'],
  },
];

const outputDirectory = path.resolve('lighthouse-reports');
fs.mkdirSync(outputDirectory, { recursive: true });

for (const [pageName, pagePath] of pages) {
  for (const mode of modes) {
    const outputPath = path.join(
      outputDirectory,
      `${pageName}-${mode.name}`,
    );

    const args = [
      'lighthouse',
      `${baseUrl}${pagePath}`,
      `--chrome-path=${chromePath}`,
      '--output=html',
      '--output=json',
      `--output-path=${outputPath}`,
      '--only-categories=performance,accessibility,best-practices,seo',
      '--quiet',
      ...mode.flags,
    ];

    console.log(
      `Auditing ${pageName} (${mode.name})...`,
    );

    const result = spawnSync(
      'npx',
      args,
      {
        stdio: 'inherit',
        shell: false,
      },
    );

    if (result.status !== 0) {
      console.error(
        `Lighthouse failed for ${pageName} (${mode.name}).`,
      );
      process.exit(result.status || 1);
    }
  }
}

console.log('Lighthouse baseline completed.');
