const API_BASE = 'http://localhost:5000';

// Helper to handle API responses
async function apiCall(endpoint, method = 'GET', data = null, isFormData = false) {
    const options = {
        method,
        headers: {}
    };

    if (data) {
        if (isFormData) {
            options.body = data;
        } else {
            options.headers['Content-Type'] = 'application/json';
            options.body = JSON.stringify(data);
        }
    }

    const response = await fetch(`${API_BASE}${endpoint}`, options);
    const result = await response.json();
    
    if (!response.ok) {
        throw new Error(result.error || 'Something went wrong');
    }
    return result;
}

// Redirect if not logged in (simplified)
function checkAuth() {
    if (!localStorage.getItem('worker_id') && !window.location.pathname.includes('login.html')) {
        window.location.href = 'login.html';
    }
}

// --- Page Specific Logic ---

// Login
async function handleLogin(e) {
    e.preventDefault();
    const worker_id = document.getElementById('worker_id').value;
    const password = document.getElementById('password').value;

    try {
        const res = await apiCall('/login', 'POST', { worker_id, password });
        localStorage.setItem('worker_id', res.worker_id);
        window.location.href = 'intake.html';
    } catch (err) {
        alert(err.message);
    }
}

// Register
async function handleRegister(e) {
    e.preventDefault();
    const worker_id = document.getElementById('reg_worker_id').value;
    const password = document.getElementById('reg_password').value;
    const confirm_password = document.getElementById('reg_confirm_password').value;

    if (password !== confirm_password) {
        return alert("Passwords do not match");
    }

    try {
        await apiCall('/register', 'POST', { worker_id, password });
        alert("Registration successful! You can now login.");
        toggleForm('login');
    } catch (err) {
        alert(err.message);
    }
}

// Patient Intake
async function handleIntake(e) {
    e.preventDefault();
    const data = {
        name: document.getElementById('name').value,
        age: document.getElementById('age').value,
        symptoms: document.getElementById('symptoms').value,
        urgency: document.getElementById('urgency').value
    };

    try {
        const res = await apiCall('/patients', 'POST', data);
        sessionStorage.setItem('current_patient_id', res.patient_id);
        window.location.href = 'triage.html';
    } catch (err) {
        alert(err.message);
    }
}

// Triage Image Upload
async function handleUpload(e) {
    e.preventDefault();
    const patient_id = sessionStorage.getItem('current_patient_id');
    const imageFile = document.getElementById('image').files[0];

    if (!imageFile) return alert("Please select an image");

    const formData = new FormData();
    formData.append('image', imageFile);
    formData.append('patient_id', patient_id);

    document.getElementById('loading').style.display = 'block';

    try {
        await apiCall('/upload', 'POST', formData, true);
        window.location.href = `result.html?id=${patient_id}`;
    } catch (err) {
        alert(err.message);
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
}

// Load Results
async function loadResults() {
    const urlParams = new URLSearchParams(window.location.search);
    const patient_id = urlParams.get('id');

    try {
        const data = await apiCall(`/results/${patient_id}`);
        
        document.getElementById('p-name').textContent = data.name;
        document.getElementById('p-age').textContent = data.age;
        document.getElementById('p-symptoms').textContent = data.symptoms;
        
        const resImg = document.getElementById('res-image');
        resImg.src = `${API_BASE}/uploads/${data.image_path}`;
        
        const predLabel = document.getElementById('pred-label');
        predLabel.textContent = data.prediction;
        predLabel.className = `urgency-badge urgency-${data.prediction}`;
        
        document.getElementById('confidence').textContent = `${(data.confidence * 100).toFixed(2)}%`;
        
        const rec = document.getElementById('recommendation');
        if (data.prediction === 'RED') rec.textContent = "IMMEDIATE ATTENTION REQUIRED. Alert clinical team now.";
        else if (data.prediction === 'YELLOW') rec.textContent = "Stable but requires monitoring. Assign to next available bed.";
        else rec.textContent = "Low priority. Transfer to waiting area.";

    } catch (err) {
        alert(err.message);
    }
}

// Logout
function logout() {
    localStorage.removeItem('worker_id');
    window.location.href = 'login.html';
}
