import { test, expect } from '@playwright/test';

const publicPages = [
  ['/index.html', 'en'],
  ['/about.html', 'en'],
  ['/services.html', 'en'],
  ['/style-quiz.html', 'en'],
  ['/consultation.html', 'en'],
  ['/privacy.html', 'en'],
  ['/pt/index.html', 'pt-BR'],
  ['/pt/sobre.html', 'pt-BR'],
  ['/pt/servicos.html', 'pt-BR'],
  ['/pt/quiz-de-estilo.html', 'pt-BR'],
  ['/pt/consulta.html', 'pt-BR'],
  ['/pt/privacidade.html', 'pt-BR'],
];

for (const [path, lang] of publicPages) {
  test(`${path} loads correctly`, async ({ page }) => {
    const pageErrors = [];
    const localRequestFailures = [];
    const badLocalResponses = [];

    page.on('pageerror', error => {
      pageErrors.push(error.message);
    });

    page.on('requestfailed', request => {
      const url = new URL(request.url());

      if (url.origin === 'http://127.0.0.1:8000') {
        localRequestFailures.push(
          `${url.pathname}: ${request.failure()?.errorText ?? 'unknown'}`,
        );
      }
    });

    page.on('response', response => {
      const url = new URL(response.url());

      if (
        url.origin === 'http://127.0.0.1:8000'
        && response.status() >= 400
      ) {
        badLocalResponses.push(
          `${response.status()} ${url.pathname}`,
        );
      }
    });

    const response = await page.goto(
      path,
      { waitUntil: 'networkidle' },
    );

    expect(response).not.toBeNull();
    expect(response.status()).toBeLessThan(400);

    await expect(page.locator('html')).toHaveAttribute('lang', lang);
    await expect(page).toHaveTitle(/Not Normal Style/i);
    await expect(page.locator('main#main-content')).toHaveCount(1);
    await expect(page.locator('.skip-link')).toHaveCount(1);

    expect(pageErrors).toEqual([]);
    expect(localRequestFailures).toEqual([]);
    expect(badLocalResponses).toEqual([]);
  });
}

test(
  'English skip link moves focus to main content',
  async ({ page }, testInfo) => {
    testInfo.skip(
      testInfo.project.name === 'mobile-safari',
      'Covered by desktop automation and manual Safari testing.',
    );

    await page.goto('/index.html');
    await page.keyboard.press('Tab');

    const skipLink = page.locator('.skip-link');
    await expect(skipLink).toBeFocused();
    await expect(skipLink).toBeVisible();

    await page.keyboard.press('Enter');
    await expect(page).toHaveURL(/#main-content$/);
  },
);

test(
  'Portuguese skip link moves focus to main content',
  async ({ page }, testInfo) => {
    testInfo.skip(
      testInfo.project.name === 'mobile-safari',
      'Covered by desktop automation and manual Safari testing.',
    );

    await page.goto('/pt/index.html');
    await page.keyboard.press('Tab');

    const skipLink = page.locator('.skip-link');
    await expect(skipLink).toBeFocused();
    await expect(skipLink).toBeVisible();

    await page.keyboard.press('Enter');
    await expect(page).toHaveURL(/#main-content$/);
  },
);
