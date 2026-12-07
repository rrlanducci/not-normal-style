(() => {
  const styles = {
    sporty: { title: "Esportivo", summary: "Você se identifica com praticidade, conforto e roupas que acompanham a forma como vive e se movimenta no dia a dia.", qualities: ["Conforto", "Versatilidade", "Naturalidade"], guidance: "Comece com sobreposições descontraídas, tecidos respiráveis e peças práticas. Depois, acrescente acabamento por meio de textura, proporção e acessórios escolhidos com intenção." },
    traditional: { title: "Tradicional", summary: "Você valoriza coordenação, segurança e um guarda-roupa adequado a diferentes situações.", qualities: ["Clássico", "Coordenado", "Confiável"], guidance: "Aprimore fórmulas confiáveis com ótimo caimento, alfaiataria bem escolhida e pequenos detalhes que tornem combinações conhecidas mais pessoais." },
    elegant: { title: "Elegante", summary: "Você se identifica naturalmente com refinamento, qualidade e um resultado elegante sem excessos.", qualities: ["Sofisticação", "Qualidade", "Precisão"], guidance: "Explore cores tonais, tecidos de excelente qualidade e silhuetas limpas. Deixe que o caimento, o acabamento e a moderação criem impacto." },
    creative: { title: "Criativo", summary: "Você vê a roupa como uma forma de expressar individualidade e aprecia combinações criativas, em vez de fórmulas predefinidas.", qualities: ["Originalidade", "Experimentação", "Expressão"], guidance: "Use textura, sobreposição, proporção e combinações inesperadas. Repita algumas cores ou formas para manter o resultado coerente." },
    alluring: { title: "Sedutor", summary: "Você se identifica com silhuetas confiantes e detalhes que criam presença e valorizam o corpo de forma intencional.", qualities: ["Confiança", "Presença", "Sensualidade"], guidance: "Explore silhuetas definidas, texturas marcantes e detalhes de impacto bem escolhidos. Equilibre presença, caimento e conforto para que o resultado continue autenticamente seu." },
    romantic: { title: "Romântico", summary: "Você aprecia suavidade, delicadeza e detalhes que trazem acolhimento e graça ao visual.", qualities: ["Delicadeza", "Acolhimento", "Graça"], guidance: "Explore tecidos fluidos, cores suaves e detalhes delicados. Misture elementos românticos com uma peça limpa ou moderna para manter o resultado atual." },
    dramatic: { title: "Dramático", summary: "Você se identifica com força, contraste e um design que transmite uma presença clara e marcante.", qualities: ["Impacto", "Estrutura", "Distinção"], guidance: "Construa o visual a partir de formas arquitetônicas, contrastes fortes ou uma peça marcante. Mantenha os demais elementos intencionais e equilibrados." }
  };

  const styleOrder = ["sporty", "traditional", "elegant", "creative", "alluring", "romantic", "dramatic"];
  const questions = [
    ["O que mais importa quando um look parece certo para você?", ["Consigo me movimentar livremente e me sentir confortável.", "Tudo parece coordenado e adequado.", "O caimento e o acabamento parecem refinados.", "A combinação parece original e pessoal.", "A silhueta me ajuda a sentir confiança e presença.", "Os detalhes parecem suaves e delicados.", "A impressão geral parece forte e marcante."]],
    ["Qual guarda-roupa seria mais fácil para você usar repetidamente?", ["Sobreposições descontraídas, peças práticas e calçados confortáveis.", "Peças essenciais coordenadas, alfaiataria e clássicos confiáveis.", "Peças essenciais de qualidade, tecidos refinados e cores tonais.", "Formas, texturas, estampas e combinações inesperadas.", "Peças ajustadas, detalhes marcantes e silhuetas definidas.", "Tecidos suaves, estampas delicadas e detalhes graciosos.", "Peças estruturadas, contrastes fortes e formas arquitetônicas."]],
    ["Como você costuma usar acessórios?", ["Devem ser práticos e fáceis de usar.", "Prefiro acessórios coordenados que completem o look.", "Escolho poucas peças refinadas e de alta qualidade.", "Uso acessórios para tornar o look mais individual.", "Gosto de acessórios que chamem atenção e acrescentem impacto.", "Prefiro detalhes pequenos, delicados ou significativos.", "Escolho acessórios ousados e com design marcante."]],
    ["Qual direção de cores parece mais natural para você?", ["Neutros fáceis com alguns toques práticos de cor.", "Combinações clássicas e coordenadas de cores.", "Combinações monocromáticas ou tonais.", "Combinações inesperadas e cores expressivas.", "Cores ousadas, vibrantes ou de alto impacto.", "Cores claras, suaves, pastéis ou neutros delicados.", "Contraste forte, combinações gráficas ou cores marcantes."]],
    ["Ao comprar algo novo, o que mais influencia sua decisão?", ["É confortável e funciona com vários looks.", "É atemporal e adequado a muitas situações.", "A qualidade, o tecido e o caimento são excelentes.", "É diferente e oferece novas possibilidades de combinação.", "Faz com que eu me sinta confiante e atraente.", "Tem um detalhe bonito e delicado.", "Seu design ou forma cria impacto imediato."]],
    ["Qual forma de se vestir mais combina com você?", ["Combino peças úteis de forma rápida e natural.", "Prefiro uma fórmula confiável que sempre pareça correta.", "Mantenho o look simples, mas presto muita atenção ao acabamento.", "Gosto de experimentar até que a combinação pareça única.", "Construo o look em torno da silhueta ou de uma peça marcante.", "Crio uma impressão suave, harmoniosa e graciosa.", "Começo com uma peça forte e construo o look ao redor dela."]],
    ["O que suas roupas devem comunicar?", ["Leveza e naturalidade.", "Segurança e confiança.", "Sofisticação e discernimento.", "Individualidade e imaginação.", "Confiança e presença.", "Acolhimento e delicadeza.", "Força e distinção."]],
    ["Qual descrição melhor representa sua vida cotidiana?", ["Ativa, informal e variada.", "Estruturada, estabelecida e previsível.", "Cuidadosa, seletiva e focada em qualidade.", "Flexível, expressiva e aberta à experimentação.", "Social, visível e atenta à apresentação.", "Pessoal, cuidadosa e atenta aos detalhes.", "Dinâmica, ambiciosa ou criativamente exigente."]]
  ].map(([text, options], index) => ({ text, options: options.map((label, i) => ({ label, style: styleOrder[i] })), index }));

  const concerns = [
    ["comfort", "Priorizo o conforto, mas meus looks parecem incompletos."],
    ["predictable", "Meu guarda-roupa é confiável, mas parece previsível demais."],
    ["outfits", "Compro peças de qualidade, mas tenho dificuldade para criar looks completos."],
    ["coherence", "Tenho muitas ideias, mas meu guarda-roupa não tem coerência."],
    ["confidence", "Quero mais confiança sem parecer exagerada."],
    ["current", "Gosto de detalhes delicados, mas tenho dificuldade para deixá-los atuais."],
    ["stronger", "Quero looks mais fortes sem sentir que estou usando uma fantasia."],
    ["unsure", "Não tenho certeza do que realmente combina comigo."]
  ];

  const intro = document.querySelector("#quiz-intro");
  const shell = document.querySelector("#quiz-shell");
  const result = document.querySelector("#quiz-result");
  if (!intro || !shell || !result) return;
  const answers = Array(9).fill(null);
  let current = 0;

  const region = document.querySelector("#question-region");
  const error = document.querySelector("#quiz-error");
  const previous = document.querySelector("#previous-question");
  const next = document.querySelector("#next-question");

  function renderQuestion() {
    const finalQuestion = current === 8;
    const number = current + 1;
    const options = finalQuestion ? concerns.map(([value, label]) => ({ value, label })) : questions[current].options.map(({ label, style }) => ({ value: style, label }));
    const title = finalQuestion ? "Qual é sua principal dificuldade com o estilo?" : questions[current].text;
    region.innerHTML = `<fieldset class="quiz-question"><legend><span>0${number}</span>${title}</legend><p class="question-help">${finalQuestion ? "Isso nos ajuda a recomendar um próximo passo útil." : "Escolha a resposta que parecer mais natural para você."}</p><div class="answer-grid">${options.map((option, index) => `<label><input type="radio" name="question-${current}" value="${option.value}" ${answers[current] === option.value ? "checked" : ""}><span><b>${String.fromCharCode(65 + index)}</b>${option.label}</span></label>`).join("")}</div></fieldset>`;
    region.querySelectorAll("input").forEach(input => input.addEventListener("change", () => { answers[current] = input.value; error.textContent = ""; }));
    previous.hidden = current === 0;
    next.textContent = finalQuestion ? "Revelar minha direção" : "Próxima";
    document.querySelector("#progress-label").textContent = `Pergunta ${number} de 9`;
    const percent = Math.round(number / 9 * 100);
    document.querySelector("#progress-percent").textContent = `${percent}%`;
    document.querySelector("#progress-bar").style.width = `${percent}%`;
    const legend = region.querySelector("legend");
    legend.setAttribute("tabindex", "-1");
    legend.focus({ preventScroll: true });
      requestAnimationFrame(() => {
        const header = document.querySelector(".site-header");
        const headerHeight = header ? header.getBoundingClientRect().height : 0;
        const questionTop = window.scrollY + shell.getBoundingClientRect().top;
        window.scrollTo({
          top: Math.max(0, questionTop - headerHeight - 16),
          left: 0,
          behavior: "auto"
        });
      });
  }

  function serviceFor(concern) {
    if (["comfort", "predictable", "outfits", "coherence"].includes(concern)) return ["Edição de Guarda-Roupa", "Tenha mais clareza sobre o que possui, identifique lacunas e crie combinações mais úteis."];
    if (["confidence", "current", "stronger"].includes(concern)) return ["Análise de Estilo Pessoal", "Defina uma direção visual que pareça natural, intencional e pessoal para você."];
    return ["Consultoria de Imagem Completa", "Explore estilo, cor, proporção e guarda-roupa em conjunto para criar uma direção pessoal completa."];
  }

  function showResult() {
    const scores = Object.fromEntries(styleOrder.map(style => [style, 0]));
    answers.slice(0, 8).forEach(style => scores[style]++);
    const ranked = styleOrder.slice().sort((a, b) => scores[b] - scores[a] || styleOrder.indexOf(a) - styleOrder.indexOf(b));
    const primary = styles[ranked[0]], secondary = styles[ranked[1]];
    const tied = scores[ranked[0]] === scores[ranked[1]];
    document.querySelector("#result-title").textContent = tied ? `${primary.title} + ${secondary.title}` : primary.title;
    document.querySelector("#result-summary").textContent = tied ? `Suas escolhas revelam uma combinação equilibrada entre ${primary.title} e ${secondary.title}. ${primary.summary} ${secondary.summary}` : primary.summary;
    document.querySelector("#secondary-title").textContent = secondary.title;
    document.querySelector("#secondary-summary").textContent = secondary.summary;
    document.querySelector("#result-qualities").innerHTML = [...new Set([...primary.qualities, ...secondary.qualities])].slice(0, 4).map(item => `<li>${item}</li>`).join("");
    document.querySelector("#result-guidance").textContent = `${primary.guidance} Sua influência ${secondary.title.toLowerCase()} pode acrescentar uma nova dimensão sem substituir sua direção principal.`;
    const [service, summary] = serviceFor(answers[8]);
    document.querySelector("#service-title").textContent = service;
    document.querySelector("#service-summary").textContent = summary;
    const params = new URLSearchParams({ style: primary.title, influence: secondary.title, concern: answers[8], service });
    document.querySelector("#consultation-link").href = `consulta.html?${params.toString()}`;
    shell.hidden = true;
    result.hidden = false;
    result.focus({ preventScroll: true });
      requestAnimationFrame(() => {
        const header = document.querySelector(".site-header");
        const headerHeight = header ? header.getBoundingClientRect().height : 0;
        const resultTop = window.scrollY + result.getBoundingClientRect().top;
        window.scrollTo({
          top: Math.max(0, resultTop - headerHeight - 16),
          left: 0,
          behavior: "auto"
        });
      });
  }

  document.querySelector("#start-quiz").addEventListener("click", () => { intro.hidden = true; shell.hidden = false; renderQuestion(); });
  previous.addEventListener("click", () => { if (current > 0) { current--; renderQuestion(); } });
  next.addEventListener("click", () => {
    if (!answers[current]) { error.textContent = "Escolha uma resposta antes de continuar."; region.querySelector("input")?.focus(); return; }
    if (current < 8) { current++; renderQuestion(); } else showResult();
  });
  document.querySelector("#restart-quiz").addEventListener("click", () => { answers.fill(null); current = 0; result.hidden = true; intro.hidden = false; document.querySelector("#start-quiz").focus(); });
})();
