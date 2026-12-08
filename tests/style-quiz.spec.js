import { test, expect } from '@playwright/test';

const quizzes = [
  {
    language: 'English',
    path: '/style-quiz.html',
    startLabel: 'Begin discovery',
    progressOne: 'Question 1 of 9',
    progressTwo: 'Question 2 of 9',
    nextLabel: 'Next',
    previousLabel: 'Previous',
    finalLabel: 'Reveal my direction',
    consultationPath: '/consultation.html',
    restartLabel: 'Start again',
  },
  {
    language: 'Portuguese',
    path: '/pt/quiz-de-estilo.html',
    startLabel: 'Começar descoberta',
    progressOne: 'Pergunta 1 de 9',
    progressTwo: 'Pergunta 2 de 9',
    nextLabel: 'Próxima',
    previousLabel: 'Anterior',
    finalLabel: 'Revelar minha direção',
    consultationPath: '/pt/consulta.html',
    restartLabel: 'Recomeçar',
  },
];

for (const quiz of quizzes) {
  test(`${quiz.language} style quiz completes and restarts`, async ({
    page,
  }) => {
    await page.goto(quiz.path);

    const intro = page.locator('#quiz-intro');
    const shell = page.locator('#quiz-shell');
    const result = page.locator('#quiz-result');
    const questionRegion = page.locator('#question-region');
    const progressLabel = page.locator('#progress-label');

    await expect(intro).toBeVisible();
    await expect(shell).toBeHidden();
    await expect(result).toBeHidden();

    await page.getByRole('button', {
      name: quiz.startLabel,
    }).click();

    await expect(intro).toBeHidden();
    await expect(shell).toBeVisible();
    await expect(progressLabel).toHaveText(quiz.progressOne);

    const firstAnswer = questionRegion.locator(
      'input[type="radio"]',
    ).first();

    await firstAnswer.check();
    await expect(firstAnswer).toBeChecked();

    await page.getByRole('button', {
      name: quiz.nextLabel,
      exact: true,
    }).click();

    await expect(progressLabel).toHaveText(quiz.progressTwo);

    await page.getByRole('button', {
      name: quiz.previousLabel,
      exact: true,
    }).click();

    await expect(progressLabel).toHaveText(quiz.progressOne);

    const restoredAnswer = questionRegion.locator(
      'input[type="radio"]',
    ).first();

    await expect(restoredAnswer).toBeChecked();

    await page.getByRole('button', {
      name: quiz.nextLabel,
      exact: true,
    }).click();

    await expect(progressLabel).toHaveText(quiz.progressTwo);

    /*
     * Answer Questions 2 through 8.
     * The first answer is selected consistently to make the result
     * deterministic.
     */
    for (let question = 2; question <= 8; question += 1) {
      const answer = questionRegion.locator(
        'input[type="radio"]',
      ).first();

      await answer.check();
      await expect(answer).toBeChecked();

      await page.getByRole('button', {
        name: quiz.nextLabel,
        exact: true,
      }).click();
    }

    await expect(progressLabel).toHaveText(
      quiz.language === 'English'
        ? 'Question 9 of 9'
        : 'Pergunta 9 de 9',
    );

    const finalAnswer = questionRegion.locator(
      'input[type="radio"]',
    ).first();

    await finalAnswer.check();
    await expect(finalAnswer).toBeChecked();

    await page.getByRole('button', {
      name: quiz.finalLabel,
      exact: true,
    }).click();

    await expect(shell).toBeHidden();
    await expect(result).toBeVisible();
    await expect(result).toBeFocused();

    await expect(page.locator('#result-title')).not.toBeEmpty();
    await expect(page.locator('#result-summary')).not.toBeEmpty();
    await expect(page.locator('#secondary-title')).not.toBeEmpty();
    await expect(page.locator('#service-title')).not.toBeEmpty();

    const consultationLink = page.locator('#consultation-link');

    await expect(consultationLink).toBeVisible();

    const href = await consultationLink.getAttribute('href');

    expect(href).not.toBeNull();

    const resultUrl = new URL(
      href,
      `http://127.0.0.1:8000${quiz.path}`,
    );

    expect(resultUrl.pathname).toBe(quiz.consultationPath);
    expect(resultUrl.searchParams.get('style')).toBeTruthy();
    expect(resultUrl.searchParams.get('influence')).toBeTruthy();
    expect(resultUrl.searchParams.get('concern')).toBeTruthy();
    expect(resultUrl.searchParams.get('service')).toBeTruthy();

    await page.getByRole('button', {
      name: quiz.restartLabel,
      exact: true,
    }).click();

    await expect(result).toBeHidden();
    await expect(shell).toBeHidden();
    await expect(intro).toBeVisible();

    const startButton = page.getByRole('button', {
      name: quiz.startLabel,
      exact: true,
    });

    await expect(startButton).toBeFocused();

    /*
     * Start again to confirm the previous answers were cleared and
     * the quiz returns to Question 1.
     */
    await startButton.click();

    await expect(progressLabel).toHaveText(quiz.progressOne);

    await expect(
      questionRegion.locator('input[type="radio"]:checked'),
    ).toHaveCount(0);
  });
}
