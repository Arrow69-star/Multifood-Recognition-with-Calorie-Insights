// ═══════════════════════════════════════════════════════════
// SECTION 1: Configuration & Constants
// ═══════════════════════════════════════════════════════════
const API_URL = "/api/predict";

const CLASS_COLORS = {
    "roti": "#FF6B6B",        // Red
    "egg": "#FECA57",         // Yellow/Orange
    "drink": "#48DBFB",       // Light Blue
    "fruits": "#FF9FF3",      // Pink
    "vegetables": "#1DD1A1",  // Green
    "salad": "#54A0FF",       // Blue
    "pizza_slice": "#FF6348", // Orange Red
    "pulao": "#FFA502",       // Orange
    "bread_slice": "#C8D6E5", // Light Gray Blue
    "rice": "#FFFFFF"         // White
};

// ═══════════════════════════════════════════════════════════
// SECTION 2: DOM References
// ═══════════════════════════════════════════════════════════
const uploadZone = document.getElementById("upload-zone");
const fileInput = document.getElementById("file-input");
const btnUpload = document.getElementById("btn-upload");
const btnClear = document.getElementById("btn-clear");
const btnSample1 = document.getElementById("btn-sample1");
const btnSample2 = document.getElementById("btn-sample2");
const btnSample3 = document.getElementById("btn-sample3");

const displayContainer = document.getElementById("display-container");
const uploadedImage = document.getElementById("uploaded-image");
const canvas = document.getElementById("canvas-overlay");
const ctx = canvas.getContext("2d");

const loadingState = document.getElementById("loading-state");
const errorState = document.getElementById("error-state");
const errorMessage = document.getElementById("error-message");
const emptyState = document.getElementById("empty-state");
const resultsContent = document.getElementById("results-content");
const detectionsList = document.getElementById("detections-list");
const totalCaloriesEl = document.getElementById("total-calories");
const totalItemsEl = document.getElementById("total-items");

let currentImageFile = null;
let currentDetections = null;

// ═══════════════════════════════════════════════════════════
// SECTION 3: Initialization
// ═══════════════════════════════════════════════════════════
document.addEventListener("DOMContentLoaded", () => {
    initUploadHandlers();
    
    // Sample images
    btnSample1.addEventListener("click", () => loadSampleImage("/static/assets/sample1.jpg"));
    btnSample2.addEventListener("click", () => loadSampleImage("/static/assets/sample2.jpg"));
    btnSample3.addEventListener("click", () => loadSampleImage("/static/assets/sample3.jpg"));
    
    // Clear button
    btnClear.addEventListener("click", clearApp);
    
    // Handle Window Resize to redraw canvas
    window.addEventListener("resize", () => {
        if (currentImageFile && currentDetections) {
            drawBoundingBoxes(currentDetections.detections, currentDetections.image_width, currentDetections.image_height);
        }
    });
});

// ═══════════════════════════════════════════════════════════
// SECTION 4: Upload Handlers
// ═══════════════════════════════════════════════════════════
function initUploadHandlers() {
    // Click Upload Zone or Button
    uploadZone.addEventListener("click", () => fileInput.click());
    btnUpload.addEventListener("click", () => fileInput.click());

    // File Input Change
    fileInput.addEventListener("change", (e) => {
        if (e.target.files.length > 0) handleFile(e.target.files[0]);
    });

    // Drag and Drop
    uploadZone.addEventListener("dragover", (e) => {
        e.preventDefault();
        uploadZone.classList.add("dragover");
    });
    uploadZone.addEventListener("dragleave", () => {
        uploadZone.classList.remove("dragover");
    });
    uploadZone.addEventListener("drop", (e) => {
        e.preventDefault();
        uploadZone.classList.remove("dragover");
        if (e.dataTransfer.files.length > 0) handleFile(e.dataTransfer.files[0]);
    });
}

function handleFile(file) {
    if (!file.type.startsWith("image/")) {
        showError("Please upload a valid image file.");
        return;
    }

    currentImageFile = file;
    
    // Show image preview
    const reader = new FileReader();
    reader.onload = (e) => {
        uploadedImage.src = e.target.result;
        uploadZone.classList.add("hidden");
        displayContainer.classList.remove("hidden");
        btnClear.classList.remove("hidden");
        
        // Wait for image to load before drawing empty canvas
        uploadedImage.onload = () => {
            clearCanvas();
            sendToAPI(file);
        };
    };
    reader.readAsDataURL(file);
}

async function loadSampleImage(url) {
    showLoading();
    try {
        const response = await fetch(url);
        if (!response.ok) throw new Error("Sample image not found.");
        const blob = await response.blob();
        const file = new File([blob], url.split('/').pop(), { type: blob.type });
        handleFile(file);
    } catch (e) {
        showError("Failed to load sample image.");
        hideLoading();
    }
}

// ═══════════════════════════════════════════════════════════
// SECTION 5: API Communication
// ═══════════════════════════════════════════════════════════
async function sendToAPI(file) {
    showLoading();
    
    const formData = new FormData();
    formData.append("file", file);

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            body: formData
        });

        const data = await response.json();
        
        if (data.success) {
            currentDetections = data;
            drawBoundingBoxes(data.detections, data.image_width, data.image_height);
            renderResults(data);
        } else {
            showError(data.message || "An error occurred during prediction.");
        }
    } catch (err) {
        console.error(err);
        showError("Failed to connect to the backend server.");
    } finally {
        hideLoading();
    }
}

// ═══════════════════════════════════════════════════════════
// SECTION 6: Canvas Drawing
// ═══════════════════════════════════════════════════════════
function clearCanvas() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
}

function drawBoundingBoxes(detections, origWidth, origHeight) {
    // Set internal canvas resolution to exactly match original image
    canvas.width = origWidth;
    canvas.height = origHeight;
    
    clearCanvas();

    detections.forEach(det => {
        const color = CLASS_COLORS[det.class_name] || "#FFFFFF";
        const box = det.bbox;
        
        // Use raw coordinates; CSS scales the visual representation
        const x = box.x1;
        const y = box.y1;
        const width = box.x2 - box.x1;
        const height = box.y2 - box.y1;

        // Draw Box
        ctx.strokeStyle = color;
        ctx.lineWidth = Math.max(3, origWidth / 250);
        ctx.strokeRect(x, y, width, height);

        // Draw Label Background
        const labelText = `${det.class_name} ${(det.confidence * 100).toFixed(1)}%`;
        const fontSize = Math.max(14, origWidth / 45);
        ctx.font = `${fontSize}px Inter, sans-serif`;
        const textWidth = ctx.measureText(labelText).width;
        
        const padding = fontSize * 0.4;
        const bgHeight = fontSize + padding * 2;
        
        ctx.fillStyle = color;
        ctx.fillRect(x, Math.max(0, y - bgHeight), textWidth + padding * 2, bgHeight);

        // Draw Label Text
        ctx.fillStyle = "#000000"; // Black text on colored bg
        ctx.fillText(labelText, x + padding, Math.max(0, y - bgHeight) + fontSize + padding * 0.5);
    });
}
// ═══════════════════════════════════════════════════════════
// SECTION 7: Results Rendering
// ═══════════════════════════════════════════════════════════
function renderResults(data) {
    if (data.detections.length === 0) {
        showError("No food items detected in this image.");
        return;
    }

    // Update Summary
    totalCaloriesEl.textContent = `${data.summary.total_calories} kcal`;
    totalItemsEl.textContent = `${data.summary.total_items} items detected`;

    // Clear list
    detectionsList.innerHTML = "";

    // Generate Cards
    data.detections.forEach((det, index) => {
        const color = CLASS_COLORS[det.class_name] || "#FFF";
        
        const card = document.createElement("div");
        card.className = "detection-card";
        card.style.borderLeftColor = color;
        card.style.animationDelay = `${index * 0.1}s`; // Staggered animation
        
        card.innerHTML = `
            <div class="det-header">
                <div class="det-title">
                    <span>${det.icon}</span>
                    <span style="text-transform: capitalize;">${det.class_name.replace(/_/g, ' ')}</span>
                </div>
                <div class="det-conf">${(det.confidence * 100).toFixed(1)}%</div>
            </div>
            <div class="det-details">
                <div class="det-cal">${det.estimated_calories} kcal</div>
                <div>Portion: <strong>${det.estimated_portion}</strong></div>
                <div style="grid-column: span 2; opacity: 0.8; font-size: 0.8rem;">
                    Serving: ${det.serving_size} (${det.calories_per_serving} kcal/srv)
                </div>
                <div style="grid-column: span 2;">
                    <div class="macros-row">
                        <span class="macro protein">🥩 ${det.protein_g}g protein</span>
                        <span class="macro carbs">🌾 ${det.carbs_g}g carbs</span>
                        <span class="macro fat">🧈 ${det.fat_g}g fat</span>
                    </div>
                </div>
            </div>
        `;
        
        detectionsList.appendChild(card);
    });

    // Show Results
    emptyState.classList.add("hidden");
    errorState.classList.add("hidden");
    resultsContent.classList.remove("hidden");
}

// ═══════════════════════════════════════════════════════════
// SECTION 8: UI Utilities
// ═══════════════════════════════════════════════════════════
function showLoading() {
    emptyState.classList.add("hidden");
    errorState.classList.add("hidden");
    resultsContent.classList.add("hidden");
    loadingState.classList.remove("hidden");
}

function hideLoading() {
    loadingState.classList.add("hidden");
}

function showError(msg) {
    hideLoading();
    emptyState.classList.add("hidden");
    resultsContent.classList.add("hidden");
    errorState.classList.remove("hidden");
    errorMessage.textContent = msg;
}

function clearApp() {
    fileInput.value = "";
    currentImageFile = null;
    currentDetections = null;
    
    uploadZone.classList.remove("hidden");
    displayContainer.classList.add("hidden");
    btnClear.classList.add("hidden");
    
    clearCanvas();
    
    resultsContent.classList.add("hidden");
    errorState.classList.add("hidden");
    loadingState.classList.add("hidden");
    emptyState.classList.remove("hidden");
}
