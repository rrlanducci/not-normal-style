import { test, expect } from '@playwright/test';

const pages = [
  {
    path: '/index.html',
    submenuLabel: 'Show service categories',
  },
  {
    path: '/pt/index.html',
    submenuLabel: 'Mostrar categorias de serviço',
  },
];

for (const pageDefinition of pages) {
  test.describe(`${pageDefinition.path} mobile navigation`, () => {
    test.beforeEach(async ({ page }, testInfo) => {
      testInfo.skip(
        testInfo.project.name !== 'mobile-safari',
        'Mobile menu is tested in the mobile project.',
      );

      await page.goto(pageDefinition.path);
    });

    test('opens and closes with the menu button', async ({ page }) => {
      const menuButton = page.locator('.menu-button');
      const navigation = page.locator('#main-navigation');

      await expect(menuButton).toBeVisible();
      await expect(menuButton).toHaveAttribute(
        'aria-expanded',
        'false',
      );
      await expect(navigation).not.toHaveClass(/is-open/);

      await menuButton.click();

      await expect(menuButton).toHaveAttribute(
        'aria-expanded',
        'true',
      );
      await expect(navigation).toHaveClass(/is-open/);
      await expect(navigation).toBeVisible();

      await menuButton.click();

      await expect(menuButton).toHaveAttribute(
        'aria-expanded',
        'false',
      );
      await expect(navigation).not.toHaveClass(/is-open/);
    });

    test('opens the services submenu', async ({ page }) => {
      const menuButton = page.locator('.menu-button');
      const submenuButton = page.locator('.submenu-button');
      const submenu = page.locator('#services-submenu');

      await menuButton.click();
      await submenuButton.click();

      await expect(submenuButton).toHaveAttribute(
        'aria-expanded',
        'true',
      );
      await expect(submenu).toHaveClass(/is-open/);
      await expect(submenu).toBeVisible();
    });

    test('Escape closes the submenu and main menu', async ({ page }) => {
      const menuButton = page.locator('.menu-button');
      const navigation = page.locator('#main-navigation');
      const submenuButton = page.locator('.submenu-button');
      const submenu = page.locator('#services-submenu');

      await menuButton.click();
      await submenuButton.click();

      await page.keyboard.press('Escape');

      await expect(menuButton).toHaveAttribute(
        'aria-expanded',
        'false',
      );
      await expect(submenuButton).toHaveAttribute(
        'aria-expanded',
        'false',
      );
      await expect(navigation).not.toHaveClass(/is-open/);
      await expect(submenu).not.toHaveClass(/is-open/);
      await expect(menuButton).toBeFocused();
    });
  });
}
