const $=id=>document.getElementById(id);let version=null,loadedPath=null;
async function call(op,extra={}){const r=await chrome.runtime.sendNativeMessage("com.localbridge.host",{op,...extra});if(!r.ok)throw Error(r.error);return r;}
function run(fn){return async()=>{try{await fn();}catch(e){$("status").textContent=e.message;}};}
$("list").onclick=run(async()=>{const r=await call("list");$("files").replaceChildren(...r.files.map(p=>new Option(p,p)));$("status").textContent=r.root;});
$("files").onchange=()=>{$("path").value=$("files").value;version=null;loadedPath=null;};
$("read").onclick=run(async()=>{const p=$("path").value;const r=await call("read",{path:p});$("content").value=r.content;version=r.version;loadedPath=p;$("status").textContent="已读取";});
$("copy").onclick=run(async()=>{await navigator.clipboard.writeText($("content").value);$("status").textContent="已复制，请主动粘贴到对话";});
$("save").onclick=run(async()=>{const p=$("path").value;if(!confirm("保存到 "+p+"？已有文件必须先读取。"))return;const r=await call("write",{path:p,content:$("content").value,version:loadedPath===p?version:null});version=r.version;loadedPath=p;$("status").textContent="已保存";});
$("paste").onclick=run(async()=>{$("content").value=await navigator.clipboard.readText();});
$("preview").onclick=run(async()=>{const p=$("path").value;const r=await call("preview",{path:p,content:$("content").value,version:loadedPath===p?version:null});$("diff").textContent=r.diff+(r.truncated?"\n[预览已截断]":"");});
