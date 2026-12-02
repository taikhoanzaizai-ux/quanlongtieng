'use strict';
const REWRITE_PROVIDERS={
  "openai": {
    "label": "OpenAI · GPT",
    "endpoint": "https://api.openai.com/v1",
    "protocol": "responses",
    "env": "OPENAI_API_KEY",
    "key_url": "https://platform.openai.com/api-keys",
    "key_label": "Tạo API key OpenAI",
    "paid": true,
    "note": "Dùng OpenAI API, thanh toán riêng với ChatGPT. Model khả dụng phụ thuộc tài khoản API của bạn. Không cần cài Ollama.",
    "models": [
      {
        "id": "gpt-6.1-sol",
        "label": "GPT-6.1 Sol · cân bằng"
      },
      {
        "id": "gpt-6-luna",
        "label": "GPT-6 Luna · tiết kiệm"
      },
      {
        "id": "gpt-6-astra",
        "label": "GPT-6 Astra · tác vụ phức tạp"
      }
    ]
  },
  "gemini": {
    "label": "Google · Gemini",
    "endpoint": "https://generativelanguage.googleapis.com/v1beta/openai",
    "protocol": "chat",
    "env": "GEMINI_API_KEY",
    "key_url": "https://aistudio.google.com/apikey",
    "key_label": "Tạo Gemini API key",
    "paid": true,
    "note": "Dùng API key Google AI Studio. Hạn mức, model và phí phụ thuộc tài khoản Google; không dùng API key OpenAI.",
    "models": [
      {
        "id": "gemini-3.8-flash",
        "label": "Gemini 3.8 Flash"
      }
    ]
  },
  "deepseek": {
    "label": "DeepSeek",
    "endpoint": "https://api.deepseek.com",
    "protocol": "chat",
    "env": "DEEPSEEK_API_KEY",
    "key_url": "https://platform.deepseek.com/api_keys",
    "key_label": "Tạo DeepSeek API key",
    "paid": true,
    "note": "Dùng API key DeepSeek và số dư riêng của dịch vụ. Có thể tải danh sách model theo tài khoản.",
    "models": [
      {
        "id": "deepseek-flash",
        "label": "DeepSeek Flash"
      },
      {
        "id": "deepseek-v4-pro",
        "label": "DeepSeek V4 Pro"
      }
    ]
  },
  "ollama": {
    "label": "Ollama · chạy trên máy",
    "endpoint": "http://127.0.0.1:11435/v1",
    "protocol": "chat",
    "env": "",
    "key_url": "https://ollama.com/download/windows",
    "key_label": "Cài Ollama cho Windows",
    "paid": false,
    "note": "Không cần API key. Cài Ollama và tải model qua CAI_AI_KICH_BAN.bat. Chọn model đã cài trên máy; tốc độ phụ thuộc cấu hình.",
    "models": [
      {
        "id": "qwen2.5:7b",
        "label": "Qwen2.5 7B"
      },
      {
        "id": "qwen2.5:3b",
        "label": "Qwen2.5 3B · nhẹ hơn"
      },
      {
        "id": "llama3.1:8b",
        "label": "Llama 3.1 8B"
      },
      {
        "id": "gemma3:4b",
        "label": "Gemma 3 4B"
      }
    ]
  },
  "custom": {
    "label": "API tùy chỉnh",
    "endpoint": "",
    "protocol": "chat",
    "env": "REVOICE_API_KEY",
    "key_url": "",
    "key_label": "",
    "paid": true,
    "note": "Nhập endpoint, tên model và khóa của dịch vụ bạn chọn. Hỗ trợ Chat Completions hoặc Responses; dịch vụ ngoài máy phải dùng HTTPS.",
    "models": []
  }
};
const discoveredRewriteModels={};
let activeRewriteProvider='openai';
function rewriteProviderModelOptions(provider,selected){const config=REWRITE_PROVIDERS[provider],el=$('rewriteModelPreset');el.replaceChildren();const used=new Set();for(const m of config.models){el.add(new Option(m.label,m.id));used.add(m.id)}for(const id of discoveredRewriteModels[provider]||[]){if(!used.has(id)){el.add(new Option(id,id));used.add(id)}}el.add(new Option('Nhập model khác…','__custom__'));const value=selected||config.models[0]?.id||'';$('rewriteModel').value=value;el.value=used.has(value)?value:'__custom__';$('rewriteCustomModelBox').hidden=el.value!=='__custom__';}
function configureRewriteProvider(provider,model=null,restore=null){const c=REWRITE_PROVIDERS[provider]||REWRITE_PROVIDERS.custom;const changed=activeRewriteProvider!==provider;activeRewriteProvider=provider;$('rewriteProvider').value=provider;if(changed)$('rewriteApiKey').value='';$('rewriteEndpoint').value=(provider==='custom'||provider==='ollama')&&restore?.rewriteEndpoint?restore.rewriteEndpoint:c.endpoint;$('rewriteProtocol').value=['custom','openai'].includes(provider)&&restore?.rewriteProtocol?restore.rewriteProtocol:c.protocol;$('rewriteProtocol').disabled=!['custom','openai'].includes(provider);$('rewriteEndpoint').readOnly=!['custom','ollama'].includes(provider);rewriteProviderModelOptions(provider,model);$('rewriteProviderNote').textContent=c.note;$('rewriteProviderBadge').textContent=provider==='ollama'?'LOCAL AI':'API · '+c.label;$('rewriteKeyLabel').textContent=provider==='ollama'?'API key (không cần với Ollama local)':'API key '+c.label;$('rewriteApiKey').placeholder=provider==='ollama'?'Để trống với Ollama local':`Nhập key hoặc dùng biến môi trường ${c.env}`;$('rewriteGetKey').hidden=!c.key_url;if(c.key_url){$('rewriteGetKey').href=c.key_url;$('rewriteGetKey').textContent=c.key_label+' ↗'}$('rewriteConnectionStatus').textContent=provider==='ollama'?'Danh sách gợi ý. Tải danh sách để xem model đã cài trên máy.':'Danh sách gợi ý. Tải danh sách để xem model từ tài khoản của bạn.';}
function restoreRewriteProvider(d){let provider=d.rewriteProvider;if(!REWRITE_PROVIDERS[provider]){const endpoint=d.rewriteEndpoint||'';if(/api\.openai\.com/.test(endpoint))provider='openai';else if(/generativelanguage\.googleapis\.com/.test(endpoint))provider='gemini';else if(/api\.deepseek\.com/.test(endpoint))provider='deepseek';else if(/(?:127\.0\.0\.1|localhost):1143[45]/.test(endpoint))provider='ollama';else provider=endpoint?'custom':'openai'}configureRewriteProvider(provider,d.rewriteModel||null,d);}
function rewriteConnectionBody(){return{provider:$('rewriteProvider').value,endpoint:$('rewriteEndpoint').value,protocol:$('rewriteProtocol').value,model:$('rewriteModel').value.trim(),api_key:$('rewriteApiKey').value}}
$('rewriteProvider').onchange=()=>{configureRewriteProvider($('rewriteProvider').value);if(typeof saveRewriteDraft==='function')saveRewriteDraft()};
$('rewriteModelPreset').onchange=()=>{const value=$('rewriteModelPreset').value;$('rewriteCustomModelBox').hidden=value!=='__custom__';$('rewriteModel').value=value==='__custom__'?'':value;if(value==='__custom__')$('rewriteModel').focus();saveRewriteDraft();};
$('rewriteClearKey').onclick=()=>{$('rewriteApiKey').value='';$('rewriteConnectionStatus').textContent='Đã xóa khóa nhập trong phiên. Nếu máy có biến môi trường, tool vẫn có thể dùng khóa từ biến đó.'};
$('rewriteKeyHelp').onclick=()=>$('openaiKeyDialog').showModal();
async function rewriteProviderAction(check){if(!apiEnabled){$('rewriteConnectionStatus').textContent='Mở bản Windows qua Quân Auto Lồng Tiếng.cmd để kiểm tra API hoặc tải model. Demo web hiển thị danh sách gợi ý.';return toast('Dùng bản Windows để kết nối API thực tế.')}const body=rewriteConnectionBody(),provider=body.provider;const buttons=[$('rewriteRefreshModels'),$('rewriteTestConnection')];buttons.forEach(b=>b.disabled=true);$('rewriteConnectionStatus').textContent='Đang kết nối '+REWRITE_PROVIDERS[provider].label+'…';try{const r=await request(check?'/api/rewrite/check':'/api/rewrite/models',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});if($('rewriteProvider').value!==provider)return;if(!check){discoveredRewriteModels[provider]=r.models;rewriteProviderModelOptions(provider,body.model);saveRewriteDraft()}$('rewriteConnectionStatus').textContent=r.message;toast(check?'Đã kiểm tra kết nối API.':'Đã lấy danh sách model.')}catch(e){if($('rewriteProvider').value===provider)$('rewriteConnectionStatus').textContent=e.message;toast(e.message)}finally{buttons.forEach(b=>b.disabled=false)}}
$('rewriteRefreshModels').onclick=()=>rewriteProviderAction(false);$('rewriteTestConnection').onclick=()=>rewriteProviderAction(true);
configureRewriteProvider('openai');
