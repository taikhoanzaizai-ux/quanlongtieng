(() => {
  const button = document.getElementById("updateApp");
  const status = document.getElementById("updateStatus");

  async function request(path, method = "GET") {
    const response = await fetch("/api/update/" + path, {
      method,
      cache: "no-store",
      headers: method === "POST" ? { "Content-Type": "application/json" } : {},
      body: method === "POST" ? "{}" : undefined,
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || "Không thể cập nhật.");
    return result;
  }

  request("status").then(result => {
    if (!result.supported) button.title = "Mở bằng Quân Auto Lồng Tiếng.exe để cập nhật.";
    if (result.error) status.textContent = "Cập nhật thất bại. Đã mở lại bản cũ. " + result.error;
  }).catch(() => {});

  button.addEventListener("click", async () => {
    button.disabled = true;
    try {
      status.textContent = "Đang kiểm tra phiên bản…";
      const current = await request("status");
      if (!current.supported) {
        status.textContent = "Mở bằng Quân Auto Lồng Tiếng.exe để cập nhật.";
        return;
      }
      const result = await request("check", "POST");
      if (!result.version) {
        status.textContent = "Bạn đang dùng phiên bản mới nhất đã phát hành.";
        return;
      }
      if (!window.confirm("Có bản " + result.version + ". Hãy lưu dự án đang làm trước khi tiếp tục. Phần mềm sẽ tự đóng và mở lại sau khi cài. Cập nhật ngay?")) {
        status.textContent = "";
        return;
      }
      status.textContent = "Đang tải và xác minh bản " + result.version + "…";
      await request("prepare", "POST");
      status.textContent = "Đang cài đặt. Phần mềm sẽ tự mở lại.";
      await request("apply", "POST");
      return;
    } catch (error) {
      status.textContent = "Cập nhật chưa hoàn tất. " + error.message;
    } finally {
      button.disabled = false;
    }
  });
})();
