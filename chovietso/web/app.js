const fileInput = document.getElementById("fileInput");
const dropZone = document.getElementById("dropZone");
const fileList = document.getElementById("fileList");
const analyzeBtn = document.getElementById("analyzeBtn");
const uploadMessage = document.getElementById("uploadMessage");
let selectedFiles = [];

function setFiles(files) {
  selectedFiles = Array.from(files).filter(file => file.name.toLowerCase().endsWith(".csv"));
  fileList.innerHTML = selectedFiles.length
    ? selectedFiles.map(file => `<span class="file-chip">▤ ${escapeHtml(file.name)} · ${formatSize(file.size)}</span>`).join("")
    : '<span class="muted">Chưa có tệp CSV hợp lệ.</span>';
  analyzeBtn.disabled = selectedFiles.length === 0;
  uploadMessage.textContent = "";
  uploadMessage.className = "message";
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, char => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char]));
}
function formatSize(bytes) {
  return bytes < 1024 * 1024 ? `${(bytes/1024).toFixed(1)} KB` : `${(bytes/1024/1024).toFixed(1)} MB`;
}
fileInput.addEventListener("change", () => setFiles(fileInput.files));
["dragenter","dragover"].forEach(name => dropZone.addEventListener(name, event => {
  event.preventDefault(); dropZone.classList.add("dragover");
}));
["dragleave","drop"].forEach(name => dropZone.addEventListener(name, event => {
  event.preventDefault(); dropZone.classList.remove("dragover");
}));
dropZone.addEventListener("drop", event => setFiles(event.dataTransfer.files));

analyzeBtn.addEventListener("click", async () => {
  if (!selectedFiles.length) return;
  const total = selectedFiles.reduce((sum, file) => sum + file.size, 0);
  if (total > 20 * 1024 * 1024) {
    uploadMessage.textContent = "Tổng dung lượng vượt quá 20 MB. Vui lòng chọn ít tệp hơn.";
    uploadMessage.className = "message error"; return;
  }
  const body = new FormData();
  selectedFiles.forEach(file => body.append("files", file));
  analyzeBtn.disabled = true;
  analyzeBtn.textContent = "Đang xử lý dữ liệu...";
  uploadMessage.textContent = "Agent đang chạy 4 kỹ năng. Vui lòng chờ...";
  try {
    const response = await fetch("/api/analyze", {method:"POST", body});
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Có lỗi xảy ra.");
    renderResult(result);
    uploadMessage.textContent = "Phân tích hoàn tất. Bạn có thể xem và tải kết quả bên dưới.";
    uploadMessage.className = "message success";
    document.getElementById("results").scrollIntoView({behavior:"smooth"});
    loadHistory();
  } catch (error) {
    uploadMessage.textContent = error.message;
    uploadMessage.className = "message error";
  } finally {
    analyzeBtn.disabled = selectedFiles.length === 0;
    analyzeBtn.innerHTML = "<span>✦</span> Bắt đầu phân tích dữ liệu";
  }
});

function renderResult(result) {
  const s = result.summary || {};
  document.getElementById("inputRows").textContent = number(s.input_rows);
  document.getElementById("cleanRows").textContent = number(s.clean_rows);
  document.getElementById("quarantineRows").textContent = number(s.quarantine_rows);
  document.getElementById("duplicateRows").textContent = number(s.duplicate_rows);
  const k = result.kpis || {};
  const labels = {
    completed_transactions:"Giao dịch hoàn tất",
    revenue:"Doanh thu",
    gross_profit:"Lợi nhuận gộp",
    gross_margin_percent:"Biên lợi nhuận",
    average_completed_transaction_value:"Giá trị giao dịch hoàn tất bình quân"
  };
  document.getElementById("kpiList").innerHTML = Object.entries(labels).map(([key,label]) =>
    `<div class="kpi-row"><span>${label}</span><b>${k[key] === null || k[key] === undefined ? "Chưa xác định" : number(k[key]) + (key==="gross_margin_percent" ? "%" : "")}</b></div>`
  ).join("") + `<p class="muted">${escapeHtml(k.warning || "")}</p>`;
  const stats = (result.eda || {}).numeric_statistics || {};
  const rows = Object.entries(stats).map(([name, value]) =>
    `<tr><td>${escapeHtml(name)}</td><td>${number(value.mean)}</td><td>${number(value.median)}</td><td>${number(value.min)}</td><td>${number(value.max)}</td></tr>`
  ).join("");
  document.getElementById("edaTable").innerHTML = rows || '<tr><td colspan="5" class="empty-state">Không tìm thấy cột dạng số.</td></tr>';
  document.getElementById("diagnosisList").innerHTML = (result.diagnosis || []).map(item =>
    `<div class="insight"><b>${escapeHtml(item.title)}</b><p>${escapeHtml(item.detail)}</p></div>`
  ).join("");
  document.getElementById("downloadList").innerHTML = Object.entries(result.downloads || {}).map(([key,url]) =>
    `<a class="download-link" href="${url}">↓ ${key}.csv</a>`
  ).join("") || '<span class="muted">Không có tệp tải xuống.</span>';
}
function number(value) {
  return Number(value || 0).toLocaleString("vi-VN", {maximumFractionDigits:2});
}
async function loadHistory() {
  const target = document.getElementById("historyList");
  try {
    const response = await fetch("/api/history");
    const data = await response.json();
    target.innerHTML = data.items.length ? data.items.map(item =>
      `<div class="history-row"><b>Lần chạy #${item.id} · ${escapeHtml(item.files.join(", "))}</b><span>${new Date(item.created_at).toLocaleString("vi-VN")} · ${number(item.summary.clean_rows)} dòng sạch</span></div>`
    ).join("") : "Chưa có lịch sử phân tích.";
  } catch (_) { target.textContent = "Không tải được lịch sử."; }
}
document.getElementById("refreshHistory").addEventListener("click", loadHistory);
document.getElementById("themeToggle").addEventListener("click", () => {
  document.body.classList.toggle("dark");
  const dark = document.body.classList.contains("dark");
  document.getElementById("themeToggle").innerHTML = dark ? "☀ <span>Giao diện</span>" : "☾ <span>Giao diện</span>";
});
loadHistory();
