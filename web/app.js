const categoryToggles = document.querySelector("#categoryToggles");
const generateButton = document.querySelector("#generateButton");
const randomTopicButton = document.querySelector("#randomTopicButton");
const statusText = document.querySelector("#statusText");
const topicMeta = document.querySelector("#topicMeta");
const questionReader = document.querySelector("#questionReader");
const speedInput = document.querySelector("#speedInput");
const speedValue = document.querySelector("#speedValue");
const playButton = document.querySelector("#playButton");
const pauseButton = document.querySelector("#pauseButton");
const resetButton = document.querySelector("#resetButton");
const showAllButton = document.querySelector("#showAllButton");
const answerForm = document.querySelector("#answerForm");
const answerInput = document.querySelector("#answerInput");
const answerButton = document.querySelector("#answerButton");
const answerFeedback = document.querySelector("#answerFeedback");

let words = [];
let visibleCount = 0;
let readTimer = null;
let acceptableAnswers = [];
let powerWordIndex = null;
let answered = false;
let score = 0;

function selectedCategories() {
  return [...categoryToggles.querySelectorAll("input:checked")].map((input) => input.value);
}

function setStatus(message, isError = false) {
  statusText.textContent = message;
  statusText.classList.toggle("error", isError);
}

function setReaderEnabled(enabled) {
  playButton.disabled = !enabled;
  pauseButton.disabled = !enabled;
  resetButton.disabled = !enabled;
  showAllButton.disabled = !enabled;
  answerInput.disabled = !enabled;
  answerButton.disabled = !enabled;
}

function topicLabel(topic) {
  const details = [topic.category, topic.type, topic.creator, topic.date].filter(Boolean);
  return `${topic.title} (${details.join(" | ")})`;
}

function questionLabel(topic) {
  const details = [topic.category, topic.type].filter(Boolean);
  return details.length > 0 ? `Question metadata: ${details.join(" | ")}` : "Question ready.";
}

function splitWords(text) {
  return text.match(/\S+\s*/g) || [];
}

function parseGeneratedQuestion(text, topicTitle) {
  const answerMatch = text.match(/\[\[answer\]\]([\s\S]*?)(?=\[\[[^\]]+\]\]|$)/i);
  const citationIndex = text.search(/\[\[citation\]\]/i);
  const answerIndex = text.search(/\[\[answer\]\]/i);
  const sectionIndexes = [citationIndex, answerIndex].filter((index) => index >= 0);
  const bodyEnd = sectionIndexes.length > 0 ? Math.min(...sectionIndexes) : text.length;
  const rawBody = text.slice(0, bodyEnd);
  const beforePower = rawBody.split(/\[\[power\]\]/i)[0];
  const body = rawBody.replace(/\[\[power\]\]/gi, "").trim();
  const parsedAnswers = answerMatch ? answerMatch[1].split(/\n|;|,|\bor\b|\//i) : [];
  const answers = [topicTitle, ...parsedAnswers]
    .map((answer) => answer.replace(/^(answer|acceptable alternates?)\s*:\s*/i, "").trim())
    .filter((answer) => answer.length > 0);

  return {
    questionText: body,
    powerIndex: beforePower === rawBody ? null : splitWords(beforePower).length,
    answers,
  };
}

function renderReader() {
  if (words.length === 0) {
    questionReader.textContent = "Generate a question to begin.";
    return;
  }

  questionReader.innerHTML = words
    .slice(0, visibleCount)
    .map((word) => `<span class="visible-word">${escapeHtml(word)}</span>`)
    .join("");

  if (visibleCount === 0) {
    questionReader.innerHTML = '<span class="reader-placeholder">Press Start Reading to reveal the first clue.</span>';
  }
}

function escapeHtml(value) {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function stopReading() {
  if (readTimer !== null) {
    clearInterval(readTimer);
    readTimer = null;
  }
}

function normalizeAnswer(value) {
  return value
    .toLowerCase()
    .replace(/&/g, " and ")
    .replace(/[^a-z0-9\s]/g, " ")
    .replace(/\b(the|a|an)\b/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function editDistance(left, right) {
  const previous = Array.from({ length: right.length + 1 }, (_, index) => index);
  for (let i = 1; i <= left.length; i += 1) {
    let lastDiagonal = previous[0];
    previous[0] = i;
    for (let j = 1; j <= right.length; j += 1) {
      const oldValue = previous[j];
      const cost = left[i - 1] === right[j - 1] ? 0 : 1;
      previous[j] = Math.min(previous[j] + 1, previous[j - 1] + 1, lastDiagonal + cost);
      lastDiagonal = oldValue;
    }
  }
  return previous[right.length];
}

function isCloseAnswer(guess, answer) {
  const normalizedGuess = normalizeAnswer(guess);
  const normalizedAnswer = normalizeAnswer(answer);
  if (!normalizedGuess || !normalizedAnswer) {
    return false;
  }
  if (normalizedGuess === normalizedAnswer) {
    return true;
  }
  if (normalizedGuess.length >= 4 && normalizedAnswer.includes(normalizedGuess)) {
    return true;
  }
  if (normalizedAnswer.length >= 4 && normalizedGuess.includes(normalizedAnswer)) {
    return true;
  }

  const longerLength = Math.max(normalizedGuess.length, normalizedAnswer.length);
  const similarity = 1 - editDistance(normalizedGuess, normalizedAnswer) / longerLength;
  return similarity >= 0.74;
}

function answerIsCorrect(guess) {
  return acceptableAnswers.some((answer) => isCloseAnswer(guess, answer));
}

function primaryAnswer() {
  return acceptableAnswers[0] || "unknown answer";
}

function disableAnswering() {
  answerInput.disabled = true;
  answerButton.disabled = true;
}

function revealAnswerIfFinished() {
  if (words.length === 0 || visibleCount < words.length || answered) {
    return;
  }

  answered = true;
  disableAnswering();
  answerFeedback.textContent = `Question complete. Answer: ${primaryAnswer()}. Score: ${score}.`;
}

function submitAnswer(event) {
  event.preventDefault();
  if (answered || words.length === 0) {
    return;
  }

  const guess = answerInput.value.trim();
  if (!guess) {
    answerFeedback.textContent = "Enter an answer before buzzing.";
    return;
  }

  stopReading();
  answered = true;
  disableAnswering();

  if (answerIsCorrect(guess)) {
    const earned = powerWordIndex !== null && visibleCount <= powerWordIndex ? 15 : 10;
    score += earned;
    answerFeedback.textContent = `Correct for ${earned} points. Score: ${score}.`;
  } else {
    answerFeedback.textContent = `Not accepted. Answer: ${primaryAnswer()}. Score: ${score}.`;
  }
}

function startReading() {
  if (words.length === 0) {
    return;
  }

  stopReading();
  const wordsPerMinute = Number(speedInput.value);
  const delay = Math.max(80, Math.round(60000 / wordsPerMinute));

  readTimer = setInterval(() => {
    visibleCount += 1;
    renderReader();
    if (visibleCount >= words.length) {
      stopReading();
      revealAnswerIfFinished();
    }
  }, delay);
}

async function loadMeta() {
  const response = await fetch("/api/meta");
  const data = await response.json();
  categoryToggles.innerHTML = Object.entries(data.categories)
    .map(([category, count]) => {
      const label = category[0].toUpperCase() + category.slice(1);
      return `
        <label class="topic-toggle">
          <span>
            <input type="checkbox" value="${category}" checked>
            ${label}
          </span>
          <span class="count">${count}</span>
        </label>
      `;
    })
    .join("");
}

async function previewRandomTopic() {
  setStatus("Choosing a topic...");
  const categories = selectedCategories().join(",");
  const response = await fetch(`/api/topics?categories=${encodeURIComponent(categories)}&limit=200`);
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Could not load topics.");
  }
  if (data.topics.length === 0) {
    throw new Error("No topics match the selected categories.");
  }

  const topic = data.topics[Math.floor(Math.random() * data.topics.length)];
  topicMeta.textContent = `Preview topic: ${topicLabel(topic)}`;
  setStatus("Topic preview ready.");
}

async function generateQuestion() {
  stopReading();
  generateButton.disabled = true;
  randomTopicButton.disabled = true;
  setReaderEnabled(false);
  setStatus("Generating with Gemini. This can take a moment...");
  questionReader.textContent = "Generating...";

  try {
    const response = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ categories: selectedCategories() }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Generation failed.");
    }

    topicMeta.textContent = questionLabel(data.topic);
    const parsed = parseGeneratedQuestion(data.question, data.topic.title);
    words = splitWords(parsed.questionText);
    acceptableAnswers = parsed.answers;
    powerWordIndex = parsed.powerIndex;
    answered = false;
    visibleCount = 0;
    answerInput.value = "";
    renderReader();
    setReaderEnabled(true);
    answerFeedback.textContent = powerWordIndex === null
      ? "Question ready. Correct answers are worth 10 points."
      : "Question ready. Correct answers before the power mark are worth 15 points; afterward 10.";
    setStatus("Question ready. Press Start Reading.");
  } catch (error) {
    words = [];
    acceptableAnswers = [];
    powerWordIndex = null;
    answered = false;
    visibleCount = 0;
    questionReader.textContent = "Generation failed.";
    answerFeedback.textContent = "No active question.";
    setStatus(error.message, true);
  } finally {
    generateButton.disabled = false;
    randomTopicButton.disabled = false;
  }
}

generateButton.addEventListener("click", generateQuestion);
randomTopicButton.addEventListener("click", () => previewRandomTopic().catch((error) => setStatus(error.message, true)));
answerForm.addEventListener("submit", submitAnswer);
playButton.addEventListener("click", startReading);
pauseButton.addEventListener("click", stopReading);
resetButton.addEventListener("click", () => {
  stopReading();
  visibleCount = 0;
  answered = false;
  answerInput.disabled = false;
  answerButton.disabled = false;
  answerInput.value = "";
  answerFeedback.textContent = "Reset. Correct answers are still available for power until the marker is reached.";
  renderReader();
});
showAllButton.addEventListener("click", () => {
  stopReading();
  visibleCount = words.length;
  renderReader();
  revealAnswerIfFinished();
});
speedInput.addEventListener("input", () => {
  speedValue.textContent = speedInput.value;
  if (readTimer !== null) {
    startReading();
  }
});

loadMeta().catch((error) => setStatus(error.message, true));
