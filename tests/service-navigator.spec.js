import { test, expect } from '@playwright/test';

const navigators = [
  {
    language: 'English',
    path: '/services.html',
    firstChoice: 'Define my personal style',
    refineTitle: 'Which part of your style would you like to understand?',
    refineChoice: 'My overall style direction',
    expectedService: 'Personal Style Analysis',
    consultationPath: '/consultation.html',
    restartLabel: 'Choose a different starting point',
    uncertainChoice: 'I’m not sure where to begin',
    uncertainTitle: 'Begin with a conversation',
    backLabel: 'Back',
  },
  {
    language: 'Portuguese',
    path: '/pt/servicos.html',
    firstChoice: 'Definir meu estilo pessoal',
    refineTitle: 'Qual aspecto do seu estilo você gostaria de compreender?',
    refineChoice: 'Minha direção geral de estilo',
    expectedService: 'Análise de Estilo Pessoal',
    consultationPath: '/pt/consulta.html',
    restartLabel: 'Escolher outro ponto de partida',
    uncertainChoice: 'Ainda não sei por onde começar',
    uncertainTitle: 'Comece com uma conversa',
    backLabel: 'Voltar',
  },
];

for (const navigatorDefinition of navigators) {
  test.describe(
    `${navigatorDefinition.language} service navigator`,
    () => {
      test(
        'completes a two-step recommendation and restarts',
        async ({ page }) => {
          await page.goto(navigatorDefinition.path);

          const stepOne = page.locator(
            '#service-navigator-step-one',
          );
          const stepTwo = page.locator(
            '#service-navigator-step-two',
          );
          const result = page.locator(
            '#service-navigator-result',
          );
          const refineTitle = page.locator(
            '#service-navigator-refine-title',
          );

          await expect(stepOne).toBeVisible();
          await expect(stepTwo).toBeHidden();
          await expect(result).toBeHidden();

          await page.getByRole('button', {
            name: navigatorDefinition.firstChoice,
            exact: true,
          }).click();

          await expect(stepOne).toBeHidden();
          await expect(stepTwo).toBeVisible();
          await expect(refineTitle).toHaveText(
            navigatorDefinition.refineTitle,
          );
          await expect(refineTitle).toBeFocused();

          await page.getByRole('button', {
            name: navigatorDefinition.refineChoice,
            exact: true,
          }).click();

          await expect(stepOne).toBeHidden();
          await expect(stepTwo).toBeHidden();
          await expect(result).toBeVisible();
          await expect(result).toBeFocused();

          await expect(
            page.locator('#service-navigator-result-title'),
          ).toHaveText(navigatorDefinition.expectedService);

          await expect(
            page.locator('#service-navigator-result-copy'),
          ).not.toBeEmpty();

          const viewButton = page.locator(
            '#service-navigator-view',
          );

          await expect(viewButton).toBeVisible();
          await expect(viewButton).toHaveAttribute(
            'data-service',
            navigatorDefinition.expectedService,
          );

          const consultationLink = page.locator(
            '#service-navigator-consult',
          );

          const href = await consultationLink.getAttribute('href');

          expect(href).not.toBeNull();

          const resultUrl = new URL(
            href,
            `http://127.0.0.1:8000${navigatorDefinition.path}`,
          );

          expect(resultUrl.pathname).toBe(
            navigatorDefinition.consultationPath,
          );
          expect(resultUrl.searchParams.get('service')).toBe(
            navigatorDefinition.expectedService,
          );
          expect(resultUrl.searchParams.get('source')).toBe(
            'service-guide',
          );

          await page.getByRole('button', {
            name: navigatorDefinition.restartLabel,
            exact: true,
          }).click();

          await expect(stepOne).toBeVisible();
          await expect(stepTwo).toBeHidden();
          await expect(result).toBeHidden();

          await expect(
            page.getByRole('button', {
              name: navigatorDefinition.firstChoice,
              exact: true,
            }),
          ).toBeFocused();
        },
      );

      test(
        'returns from step two and handles the direct consultation route',
        async ({ page }) => {
          await page.goto(navigatorDefinition.path);

          const stepOne = page.locator(
            '#service-navigator-step-one',
          );
          const stepTwo = page.locator(
            '#service-navigator-step-two',
          );
          const result = page.locator(
            '#service-navigator-result',
          );

          const firstChoice = page.getByRole('button', {
            name: navigatorDefinition.firstChoice,
            exact: true,
          });

          await firstChoice.click();

          await expect(stepOne).toBeHidden();
          await expect(stepTwo).toBeVisible();

          await page.getByRole('button', {
            name: navigatorDefinition.backLabel,
            exact: true,
          }).click();

          await expect(stepOne).toBeVisible();
          await expect(stepTwo).toBeHidden();
          await expect(firstChoice).toBeFocused();

          await page.getByRole('button', {
            name: navigatorDefinition.uncertainChoice,
            exact: true,
          }).click();

          await expect(stepOne).toBeHidden();
          await expect(result).toBeVisible();
          await expect(result).toBeFocused();

          await expect(
            page.locator('#service-navigator-result-title'),
          ).toHaveText(navigatorDefinition.uncertainTitle);

          await expect(
            page.locator('#service-navigator-view'),
          ).toBeHidden();

          const consultationLink = page.locator(
            '#service-navigator-consult',
          );

          const href = await consultationLink.getAttribute('href');

          expect(href).not.toBeNull();

          const consultationUrl = new URL(
            href,
            `http://127.0.0.1:8000${navigatorDefinition.path}`,
          );

          expect(consultationUrl.pathname).toBe(
            navigatorDefinition.consultationPath,
          );
          expect(consultationUrl.searchParams.get('source')).toBe(
            'service-guide',
          );
          expect(
            consultationUrl.searchParams.has('service'),
          ).toBe(false);
        },
      );
    },
  );
}
