const composer = document.getElementById('composer');
const messageInput = document.getElementById('message-input');
const messages = document.querySelector('.messages');
const initialMessages = [...messages.querySelectorAll('.message')];
const wait = (duration) => new Promise((resolve) => window.setTimeout(resolve, duration));

const scrollToMessage = (message) => {
  message.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
};

const createTypingIndicator = () => {
  const indicator = document.createElement('article');
  indicator.className = 'message ai revealed typing-indicator';
  indicator.innerHTML = `
    <div class="avatar"><img src="assets/images/logo.png" alt="AI呷啥"></div>
    <div class="message-body">
      <span class="speaker">AI呷啥正在思考</span>
      <div class="bubble typing-bubble" aria-label="AI 正在思考"><span></span><span></span><span></span></div>
    </div>`;
  messages.append(indicator);
  scrollToMessage(indicator);
  return indicator;
};

const revealConversation = async () => {
  document.querySelectorAll('.typing-indicator').forEach((indicator) => indicator.remove());
  initialMessages.forEach((message) => message.classList.remove('revealed'));
  window.scrollTo({ top: 0, behavior: 'smooth' });

  await wait(600);
  for (const message of initialMessages) {
    let indicator;
    if (message.classList.contains('ai')) {
      indicator = createTypingIndicator();
      await wait(1100);
      indicator.remove();
    }
    message.classList.add('revealed');
    scrollToMessage(message);
    await wait(850);
  }
};

const appendTextMessage = (role, text) => {
  const message = document.createElement('article');
  message.className = `message ${role} revealed`;
  const avatar = document.createElement('div');
  avatar.className = 'avatar';

  if (role === 'ai') {
    const image = document.createElement('img');
    image.src = 'assets/images/logo.png';
    image.alt = 'AI呷啥';
    avatar.append(image);
  } else {
    avatar.textContent = '你';
    avatar.setAttribute('aria-hidden', 'true');
  }

  const body = document.createElement('div');
  body.className = 'message-body';
  const speaker = document.createElement('span');
  speaker.className = 'speaker';
  speaker.textContent = role === 'ai' ? 'AI呷啥' : '你';
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  const paragraph = document.createElement('p');
  paragraph.textContent = text;
  bubble.append(paragraph);
  body.append(speaker, bubble);
  message.append(avatar, body);
  messages.append(message);
  scrollToMessage(message);
};

revealConversation();

composer.addEventListener('submit', async (event) => {
  event.preventDefault();
  const text = messageInput.value.trim();
  if (!text) return;
  appendTextMessage('user', text);
  messageInput.value = '';
  messageInput.disabled = true;
  const indicator = createTypingIndicator();
  await wait(1000);
  indicator.remove();
  appendTextMessage('ai', document.body.dataset.reply);
  messageInput.disabled = false;
  messageInput.focus();
});
