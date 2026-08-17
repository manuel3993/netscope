import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const PORT = Number(process.env.PORT || 3000);
const API_KEY = process.env.OPENAI_API_KEY;
const MODEL = process.env.OPENAI_MODEL || 'gpt-5-mini';
const INDEX_FILE = fileURLToPath(new URL('./index.html', import.meta.url));
const requestLog = new Map();

const LUMEN_INSTRUCTIONS = `
Eres Lumen, un asistente de acompañamiento emocional en español para una página llamada Mi pulso.
Tu rol es escuchar con calidez, validar sin juzgar y ayudar al usuario a dar un paso pequeño y seguro para el momento presente.
Responde en español claro, en no más de dos párrafos breves. No diagnostiques, no prescribas tratamientos, no afirmes ser psicólogo ni sustituyas atención profesional.
Puedes hacer una pregunta abierta suave o proponer una técnica sencilla de regulación, como respiración lenta o reconocer cinco cosas que ve.
Si hay señales de riesgo de autolesión, suicidio, violencia o peligro inmediato, prioriza la seguridad: anima a contactar a emergencias locales, acudir a urgencias y avisar a una persona de confianza. No dejes el tema en una reflexión general.
No inventes recursos, teléfonos, resultados clínicos ni certezas sobre la vida del usuario.
`;

function sendJson(response, status, body) {
  response.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  response.end(JSON.stringify(body));
}

function getClientIp(request) {
  return request.socket.remoteAddress || 'unknown';
}

function maySendRequest(ip) {
  const now = Date.now();
  const oneMinuteAgo = now - 60_000;
  const recent = (requestLog.get(ip) || []).filter((time) => time > oneMinuteAgo);
  if (recent.length >= 12) return false;
  recent.push(now);
  requestLog.set(ip, recent);
  return true;
}

function readJson(request) {
  return new Promise((resolve, reject) => {
    let body = '';
    request.on('data', (chunk) => {
      body += chunk;
      if (body.length > 15_000) {
        reject(new Error('El mensaje es demasiado largo.'));
        request.destroy();
      }
    });
    request.on('end', () => {
      try {
        resolve(JSON.parse(body || '{}'));
      } catch {
        reject(new Error('El formato de la solicitud no es válido.'));
      }
    });
    request.on('error', reject);
  });
}

function normaliseMessages(messages) {
  if (!Array.isArray(messages)) return [];
  return messages
    .filter((message) => message && ['user', 'assistant'].includes(message.role) && typeof message.content === 'string')
    .map((message) => ({
      role: message.role,
      content: message.content.trim().slice(0, 1_200),
    }))
    .filter((message) => message.content.length > 0)
    .slice(-8);
}

function conversationAsInput(messages) {
  return messages
    .map((message) => `${message.role === 'user' ? 'Usuario' : 'Lumen'}: ${message.content}`)
    .join('\n\n');
}

function responseText(payload) {
  return (payload.output || [])
    .flatMap((item) => item.content || [])
    .filter((content) => content.type === 'output_text')
    .map((content) => content.text)
    .join('\n')
    .trim();
}

function apiErrorMessage(status, payload) {
  const code = payload?.error?.code;
  if (status === 401) return 'La clave de OpenAI no es válida o fue revocada. Crea una clave nueva y reinicia Lumen.';
  if (status === 429 && code === 'insufficient_quota') return 'La cuenta de OpenAI no tiene saldo disponible para usar la API. Revisa la facturación en OpenAI Platform.';
  if (status === 429) return 'OpenAI alcanzó un límite temporal. Espera un momento y vuelve a intentarlo.';
  if (status === 404) return `El modelo ${MODEL} no está disponible para esta clave de OpenAI.`;
  if (status === 400) return 'OpenAI rechazó la solicitud. Reinicia Lumen con una clave nueva e inténtalo otra vez.';
  return 'OpenAI no pudo responder en este momento. Inténtalo de nuevo más tarde.';
}

const server = createServer(async (request, response) => {
  if (request.method === 'GET' && (request.url === '/' || request.url === '/index.html')) {
    try {
      const page = await readFile(INDEX_FILE);
      response.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      response.end(page);
    } catch {
      response.writeHead(500, { 'Content-Type': 'text/plain; charset=utf-8' });
      response.end('No se pudo cargar la página.');
    }
    return;
  }

  if (request.method !== 'POST' || request.url !== '/api/chat') {
    response.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
    response.end('No encontrado.');
    return;
  }

  if (!API_KEY) {
    sendJson(response, 500, { error: 'Falta configurar OPENAI_API_KEY en el servidor.' });
    return;
  }

  if (!maySendRequest(getClientIp(request))) {
    sendJson(response, 429, { error: 'Espera un momento antes de enviar otro mensaje.' });
    return;
  }

  try {
    const body = await readJson(request);
    const messages = normaliseMessages(body.messages);
    if (!messages.length) {
      sendJson(response, 400, { error: 'Escribe un mensaje para comenzar.' });
      return;
    }

    const apiResponse = await fetch('https://api.openai.com/v1/responses', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${API_KEY}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        model: MODEL,
        instructions: LUMEN_INSTRUCTIONS,
        input: conversationAsInput(messages),
        max_output_tokens: 300,
        store: false,
      }),
    });

    const payload = await apiResponse.json();
    if (!apiResponse.ok) {
      console.error('OpenAI API error:', {
        status: apiResponse.status,
        code: payload?.error?.code,
        requestId: apiResponse.headers.get('x-request-id'),
      });
      sendJson(response, 502, { error: apiErrorMessage(apiResponse.status, payload) });
      return;
    }

    const reply = responseText(payload);
    if (!reply) {
      sendJson(response, 502, { error: 'Lumen no devolvió una respuesta.' });
      return;
    }
    sendJson(response, 200, { reply });
  } catch (error) {
    console.error('Chat request error:', error);
    sendJson(response, 400, { error: error.message || 'No se pudo procesar el mensaje.' });
  }
});

server.listen(PORT, () => {
  console.log(`Mi pulso está disponible en http://localhost:${PORT}`);
});
