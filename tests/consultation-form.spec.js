import { test, expect } from '@playwright/test';

const forms = [
  {
    language: 'English',
    path: '/consultation.html',
    preferredLanguage: 'English',
    messages: {
      review: 'Please review the highlighted fields.',
      name: 'Please enter your name.',
      email:
        'Please enter a valid email address, for example name@example.com.',
      confirmEmail: 'The email addresses must match.',
      language: 'Please select your preferred language.',
      interest: 'Please select at least one option.',
      message:
        'Please tell us briefly what you would like help with.',
      privacy:
        'Please confirm that you have read the Privacy Policy.',
    },
  },
  {
    language: 'Portuguese',
    path: '/pt/consulta.html',
    preferredLanguage: 'Portuguese',
    messages: {
      review: 'Revise os campos destacados.',
      name: 'Digite seu nome.',
      email:
        'Digite um endereço de e-mail válido, por exemplo nome@exemplo.com.',
      confirmEmail: 'Os endereços de e-mail devem ser iguais.',
      language: 'Selecione seu idioma preferencial.',
      interest: 'Selecione pelo menos uma opção.',
      message: 'Conte brevemente como podemos ajudar.',
      privacy:
        'Confirme que você leu a Política de Privacidade.',
    },
  },
];

for (const formDefinition of forms) {
  test.describe(
    `${formDefinition.language} consultation form`,
    () => {
      test(
        'shows translated validation messages and focuses the first error',
        async ({ page }) => {
          await page.goto(formDefinition.path);

          const form = page.locator('#consultation-form');
          const submitButton = form.locator('.form-submit');

          await submitButton.click();

          await expect(page.locator('#form-status')).toHaveText(
            formDefinition.messages.review,
          );

          await expect(page.locator('#full-name-error')).toHaveText(
            formDefinition.messages.name,
          );

          await expect(page.locator('#email-error')).toHaveText(
            formDefinition.messages.email,
          );

          await expect(
            page.locator('#confirm-email-error'),
          ).toHaveText(
            formDefinition.messages.confirmEmail,
          );

          await expect(page.locator('#language-error')).toHaveText(
            formDefinition.messages.language,
          );

          await expect(page.locator('#interest-error')).toHaveText(
            formDefinition.messages.interest,
          );

          await expect(page.locator('#message-error')).toHaveText(
            formDefinition.messages.message,
          );

          await expect(
            page.locator('#privacy-acknowledgement-error'),
          ).toHaveText(
            formDefinition.messages.privacy,
          );

          await expect(page.locator('#full-name')).toBeFocused();
          await expect(page.locator('#full-name')).toHaveAttribute(
            'aria-invalid',
            'true',
          );

          /*
           * Add a name but deliberately use an invalid email.
           */
          await page.locator('#full-name').fill('Test Visitor');
          await page.locator('#email').fill('not-an-email');
          await page.locator('#confirm-email').fill(
            'different@example.com',
          );

          await submitButton.click();

          await expect(page.locator('#email-error')).toHaveText(
            formDefinition.messages.email,
          );

          await expect(page.locator('#email')).toBeFocused();

          /*
           * Use a valid email and a different confirmation address.
           */
          await page.locator('#email').fill('test@example.com');
          await page.locator('#confirm-email').fill(
            'other@example.com',
          );

          await submitButton.click();

          await expect(
            page.locator('#confirm-email-error'),
          ).toHaveText(
            formDefinition.messages.confirmEmail,
          );

          await expect(
            page.locator('#confirm-email'),
          ).toBeFocused();
        },
      );

      test(
        'submits successfully through a mocked endpoint and resets',
        async ({ page }) => {
          let interceptedSubmissions = 0;

          await page.route(
            'https://formspree.io/**',
            async route => {
              interceptedSubmissions += 1;

              await route.fulfill({
                status: 200,
                contentType: 'application/json',
                body: JSON.stringify({ ok: true }),
              });
            },
          );

          await page.goto(formDefinition.path);

          const form = page.locator('#consultation-form');

          await page.locator('#full-name').fill('Test Visitor');
          await page.locator('#email').fill('test@example.com');
          await page.locator('#confirm-email').fill(
            'test@example.com',
          );

          await page.locator('#language').selectOption(
            formDefinition.preferredLanguage,
          );

          await form
            .locator('input[name="interest"]')
            .first()
            .check();

          await page.locator('#message').fill(
            'This is an automated browser test submission.',
          );

          await page
            .locator('#privacy-acknowledgement')
            .check();

          await form.locator('.form-submit').click();

          await expect.poll(
            () => interceptedSubmissions,
          ).toBe(1);

          const modal = page.locator(
            '#consultation-success-modal',
          );

          await expect(modal).toHaveAttribute(
            'aria-hidden',
            'false',
          );

          await expect(page.locator('#full-name')).toHaveValue('');
          await expect(page.locator('#email')).toHaveValue('');
          await expect(
            page.locator('#confirm-email'),
          ).toHaveValue('');
          await expect(page.locator('#message')).toHaveValue('');

          await expect(
            page.locator('#privacy-acknowledgement'),
          ).not.toBeChecked();

          await expect(
            form.locator('input[name="interest"]:checked'),
          ).toHaveCount(0);

          await expect(page.locator('#form-status')).toHaveText('');
        },
      );
    },
  );
}
