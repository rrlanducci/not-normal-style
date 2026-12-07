(() => {
  const navigator = document.querySelector("#service-navigator");
  if (!navigator) return;

  const stepOne = navigator.querySelector("#service-navigator-step-one");
  const stepTwo = navigator.querySelector("#service-navigator-step-two");
  const resultPanel = navigator.querySelector("#service-navigator-result");
  const refineTitle = navigator.querySelector("#service-navigator-refine-title");
  const refineChoices = navigator.querySelector("#service-navigator-refine");
  const resultTitle = navigator.querySelector("#service-navigator-result-title");
  const resultCopy = navigator.querySelector("#service-navigator-result-copy");
  const viewButton = navigator.querySelector("#service-navigator-view");
  const consultLink = navigator.querySelector("#service-navigator-consult");

  const serviceData = {
    "Consultoria Completa de Imagem": {
      group: "signature",
      copy: "Uma exploração completa da sua imagem, unindo estilo, cores, proporção e guarda-roupa em uma direção clara e confiante."
    },
    "Análise de Estilo Pessoal": {
      group: "discover",
      copy: "Defina a linguagem visual que mais combina com você e aprenda a expressá-la de forma consistente por meio de roupas, acessórios e styling."
    },
    "Análise de Coloração Pessoal": {
      group: "discover",
      copy: "Identifique as cores que valorizam suas características naturais e aprenda a utilizá-las com confiança em todo o seu guarda-roupa."
    },
    "Análise Corporal e de Traços Faciais": {
      group: "discover",
      copy: "Compreenda como proporção, silhueta e detalhes interagem com suas características naturais para que cada escolha de estilo seja mais intencional."
    },
    "Revisão de Guarda-Roupa": {
      group: "wardrobe",
      copy: "Enxergue seu guarda-roupa atual com mais clareza, descubra novas possibilidades de looks e identifique o que realmente está faltando."
    },
    "Guarda-Roupa Cápsula — Online": {
      group: "wardrobe",
      copy: "Construa um guarda-roupa versátil e focado, no qual cada peça apoie seu estilo, seu modo de vida e suas necessidades diárias."
    },
    "Styling e Criação de Looks": {
      group: "wardrobe",
      copy: "Transforme peças conhecidas em looks bem planejados que tornem seu guarda-roupa mais atual, relevante e fácil de usar."
    },
    "Personal Shopping": {
      group: "shopping",
      copy: "Compre com uma estratégia clara, focando em peças que complementem seu guarda-roupa, apoiem seu estilo de vida e mereçam seu espaço."
    },
    "Edição de Viagem — Styling de Mala": {
      group: "shopping",
      copy: "Viaje com um guarda-roupa cuidadosamente planejado para funcionar com seu destino, roteiro e estilo pessoal."
    },
    "Styling para Eventos": {
      group: "occasions",
      copy: "Crie um visual completo que reflita sua personalidade e responda com confiança à ocasião, ao ambiente e ao dress code."
    },
    "Consultoria de Imagem para Noivas": {
      group: "occasions",
      copy: "Crie uma imagem para o casamento que seja coerente, pessoal e autenticamente sua, da silhueta e das cores aos acessórios e detalhes finais."
    },
    "Experiência de Styling e Ensaio Fotográfico": {
      group: "occasions",
      copy: "Prepare uma seleção visualmente coerente de looks para retratos, branding, redes sociais ou fotografia editorial."
    },
    "Imagem Corporativa e Marca Pessoal": {
      group: "corporate",
      copy: "Alinhe sua imagem profissional à confiança, credibilidade e individualidade que deseja comunicar."
    },
    "Workshops Corporativos": {
      group: "corporate",
      copy: "Sessões práticas e envolventes que ajudam equipes a compreender presença profissional, imagem pessoal e escolhas de vestuário mais intencionais no ambiente de trabalho."
    }
  };

  const paths = {
    style: {
      title: "Qual aspecto do seu estilo você gostaria de compreender?",
      choices: [
        ["Minha direção geral de estilo", "Análise de Estilo Pessoal"],
        ["As cores que valorizam minhas características", "Análise de Coloração Pessoal"],
        ["Proporções, silhuetas e traços", "Análise Corporal e de Traços Faciais"]
      ]
    },
    wardrobe: {
      title: "O que tornaria seu guarda-roupa mais funcional?",
      choices: [
        ["Revisar e aprimorar o que já possuo", "Revisão de Guarda-Roupa"],
        ["Criar um guarda-roupa cápsula mais simples", "Guarda-Roupa Cápsula — Online"],
        ["Criar mais looks com peças que já possuo", "Styling e Criação de Looks"]
      ]
    },
    occasion: {
      title: "Para o que você está se preparando?",
      choices: [
        ["Um evento", "Styling para Eventos"],
        ["Um casamento", "Consultoria de Imagem para Noivas"],
        ["Um ensaio de retrato, branding ou editorial", "Experiência de Styling e Ensaio Fotográfico"]
      ]
    },
    professional: {
      title: "Para quem é o suporte de imagem profissional?",
      choices: [
        ["Uma pessoa profissional, executiva ou empreendedora", "Imagem Corporativa e Marca Pessoal"],
        ["Uma equipe ou organização", "Workshops Corporativos"]
      ]
    }
  };

  function reset() {
    stepOne.hidden = false;
    stepTwo.hidden = true;
    resultPanel.hidden = true;
    refineChoices.replaceChildren();
    const first = stepOne.querySelector("button");
    first?.focus();
  }

  function showRefinement(pathName) {
    const path = paths[pathName];
    if (!path) return;
    refineTitle.textContent = path.title;
    refineChoices.replaceChildren();
    path.choices.forEach(([label, service]) => {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = label;
      button.dataset.service = service;
      refineChoices.appendChild(button);
    });
    stepOne.hidden = true;
    resultPanel.hidden = true;
    stepTwo.hidden = false;
    refineTitle.setAttribute("tabindex", "-1");
    refineTitle.focus();
  }

  function showResult(serviceName) {
    if (serviceName === "consultation") {
      resultTitle.textContent = "Comece com uma conversa";
      resultCopy.textContent = "Compartilhe o que você gostaria de descobrir, transformar ou se preparar para viver. Sua solicitação será analisada pessoalmente, com uma recomendação do ponto de partida mais relevante.";
      viewButton.hidden = true;
      consultLink.href = "consulta.html?source=service-guide";
    } else {
      const service = serviceData[serviceName];
      if (!service) return;
      resultTitle.textContent = serviceName;
      resultCopy.textContent = service.copy;
      viewButton.hidden = false;
      viewButton.dataset.service = serviceName;
      viewButton.dataset.group = service.group;
      const params = new URLSearchParams({ service: serviceName, source: "service-guide" });
      consultLink.href = `consulta.html?${params.toString()}`;
    }
    stepOne.hidden = true;
    stepTwo.hidden = true;
    resultPanel.hidden = false;
    resultPanel.focus();
  }

  function findServiceDetails(serviceName) {
    return [...document.querySelectorAll("details.service-item")].find((details) =>
      details.querySelector("summary strong")?.textContent.trim() === serviceName
    );
  }

  navigator.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    if (button.dataset.path) showRefinement(button.dataset.path);
    if (button.dataset.service) showResult(button.dataset.service);
  });

  navigator.querySelector(".service-navigator__back").addEventListener("click", reset);
  navigator.querySelector("#service-navigator-restart").addEventListener("click", reset);

  viewButton.addEventListener("click", () => {
    const details = findServiceDetails(viewButton.dataset.service);
    if (!details) return;
    document.querySelectorAll("details.service-item[open]").forEach((item) => {
      if (item !== details) item.open = false;
    });
    details.open = true;
    details.scrollIntoView({ behavior: "smooth", block: "start" });
    window.setTimeout(() => details.querySelector("summary")?.focus(), 450);
  });
})();
