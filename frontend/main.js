const API_URL = "http://192.168.1.221:8002/generate-presentation/";

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("presentation-form");
  const loadingElem = document.getElementById("loading");
  const generateBtn = document.getElementById("generate-btn");
  const downloadBtn = document.getElementById("download-btn");
  const styleTiles = document.querySelectorAll(".style-tile");
  const templateNumberInput = document.getElementById("template_number");

  // Template selection logic
  styleTiles.forEach((tile) => {
    tile.addEventListener("click", () => {
      styleTiles.forEach((t) => t.classList.remove("selected"));
      tile.classList.add("selected");
      templateNumberInput.value = tile.dataset.value;
    });
  });

  // Form submission
  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    // Show loading, hide download button
    loadingElem.style.display = "block";
    downloadBtn.style.display = "none";
    generateBtn.disabled = true;

    try {
      // Collect form data
      const formData = new URLSearchParams();
      formData.append("template_number", templateNumberInput.value);
      formData.append("topic", document.getElementById("topic").value.trim());
      formData.append("num_slides", document.getElementById("num-slides").value);
      formData.append("voice", document.getElementById("voice").value);
      formData.append("delay_between_slides", document.getElementById("delay_between_slides").value);
      formData.append("remove_watermarks", document.getElementById("remove_watermarks").value);

      // Make API request
      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          accept: "application/json",
          "Content-Type": "application/x-www-form-urlencoded",
        },
        body: formData.toString(),
      });

      if (!response.ok) throw new Error("Failed to generate presentation");

      // Get filename from response headers
      const contentDisposition = response.headers.get("content-disposition");
      let filename = "presentation.pptx";
      if (contentDisposition) {
        const match = contentDisposition.match(/filename="?([^"]+)"?/);
        if (match && match[1]) filename = match[1];
      }

      // Create download link
      const blob = await response.blob();
      const objectUrl = URL.createObjectURL(blob);
      downloadBtn.href = objectUrl;
      downloadBtn.download = filename;
      downloadBtn.style.display = "block";
    } catch (error) {
      alert("Error: " + error.message);
    } finally {
      loadingElem.style.display = "none";
      generateBtn.disabled = false;
    }
  });
});
