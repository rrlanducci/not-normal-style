import { test, expect } from '@playwright/test';

const pagePairs = [
  ['/index.html', '/pt/index.html'],
  ['/about.html', '/pt/sobre.html'],
  ['/services.html', '/pt/servicos.html'],
  ['/style-quiz.html', '/pt/quiz-de-estilo.html'],
  ['/consultation.html', '/pt/consulta.html'],
  ['/privacy.html', '/pt/privacidade.html'],
];

for (const [englishPath, portuguesePath] of pagePairs) {
  test(`${englishPath} links to ${portuguesePath}`, async ({ page }) => {
    await page.goto(englishPath);

    const portugueseLink = page.locator(
      '.language-switch a[lang="pt-BR"]',
    );

    await expect(portugueseLink).toHaveCount(1);

    const expectedHref = portuguesePath.replace(/^\//, '');

    await expect(portugueseLink).toHaveAttribute(
      'href',
      expectedHref,
    );
  });

  test(`${portuguesePath} links to ${englishPath}`, async ({ page }) => {
    await page.goto(portuguesePath);

    const englishLink = page.locator(
      '.language-switch a[lang="en"]',
    );

    await expect(englishLink).toHaveCount(1);

    const expectedHref = `../${englishPath.replace(/^\//, '')}`;

    await expect(englishLink).toHaveAttribute(
      'href',
      expectedHref,
    );
  });
}
