document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const imagePreview = document.getElementById('image-preview');
    const analyzeBtn = document.getElementById('analyze-btn');
    const resetBtn = document.getElementById('reset-btn');
    const locationStatus = document.getElementById('location-status');
    const locationText = locationStatus.querySelector('.status-text');
    const locationIcon = locationStatus.querySelector('i');
    
    // Sections
    const inputSection = document.getElementById('input-section');
    const loadingSection = document.getElementById('loading-section');
    const resultsSection = document.getElementById('results-section');

    // State
    let selectedFile = null;
    let userLocation = { lat: null, lng: null };

    // --- Geolocation ---
    function fetchLocation() {
        if ("geolocation" in navigator) {
            navigator.geolocation.getCurrentPosition(
                (position) => {
                    userLocation.lat = position.coords.latitude;
                    userLocation.lng = position.coords.longitude;
                    
                    locationStatus.className = 'status-badge success';
                    locationIcon.className = 'ph ph-check-circle';
                    locationText.textContent = 'Location Acquired';
                    
                    checkReadyState();
                },
                (error) => {
                    console.warn("Geolocation error:", error);
                    locationStatus.className = 'status-badge error';
                    locationIcon.className = 'ph ph-warning-circle';
                    locationText.textContent = 'Location Denied/Failed';
                    
                    // Fallback to a default location for demo purposes if failed
                    userLocation.lat = 40.7128;
                    userLocation.lng = -74.0060;
                    checkReadyState();
                }
            );
        } else {
            locationStatus.className = 'status-badge error';
            locationText.textContent = 'Geolocation not supported';
            userLocation.lat = 40.7128;
            userLocation.lng = -74.0060;
            checkReadyState();
        }
    }

    // Call on load
    fetchLocation();

    // --- Drag and Drop Handling ---
    dropZone.addEventListener('click', () => fileInput.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            handleFile(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files && e.target.files.length > 0) {
            handleFile(e.target.files[0]);
        }
    });

    function handleFile(file) {
        if (!file.type.startsWith('image/')) {
            alert('Please select a valid image file.');
            return;
        }

        selectedFile = file;
        
        // Show preview
        const reader = new FileReader();
        reader.onload = (e) => {
            imagePreview.src = e.target.result;
            imagePreview.classList.remove('hidden');
        };
        reader.readAsDataURL(file);

        checkReadyState();
    }

    function checkReadyState() {
        if (selectedFile && userLocation.lat !== null) {
            analyzeBtn.disabled = false;
        }
    }

    // --- API Interaction ---
    analyzeBtn.addEventListener('click', async () => {
        if (!selectedFile || userLocation.lat === null) return;

        // UI Transition to Loading
        inputSection.classList.add('hidden');
        loadingSection.classList.remove('hidden');

        // Prepare FormData
        const formData = new FormData();
        formData.append('image', selectedFile);
        formData.append('lat', userLocation.lat);
        formData.append('lng', userLocation.lng);

        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) throw new Error('Network response was not ok');
            
            const data = await response.json();
            
            // Populate Results
            populateResults(data);
            
            // UI Transition to Results
            loadingSection.classList.add('hidden');
            resultsSection.classList.remove('hidden');
            
        } catch (error) {
            console.error('Error during analysis:', error);
            alert('An error occurred during analysis. Please try again.');
            
            // Reset UI
            loadingSection.classList.add('hidden');
            inputSection.classList.remove('hidden');
        }
    });

    function populateResults(data) {
        // Diagnosis
        document.getElementById('res-disease').textContent = data.diagnosis.disease;
        document.getElementById('res-description').textContent = data.diagnosis.description;
        
        const confidenceVal = document.getElementById('res-confidence-val');
        const confidenceFill = document.getElementById('res-confidence-fill');
        
        confidenceVal.textContent = data.diagnosis.confidence;
        // Small delay to allow CSS transition to run after element is visible
        setTimeout(() => {
            confidenceFill.style.width = `${data.diagnosis.confidence}%`;
        }, 100);

        // Treatment
        document.getElementById('res-treatment').textContent = data.treatment;

        // Weather & Action
        document.getElementById('res-temp').textContent = data.weather.temperature;
        document.getElementById('res-wind').textContent = data.weather.windspeed;
        document.getElementById('res-action-window').textContent = data.action_window;
    }

    // --- Reset ---
    resetBtn.addEventListener('click', () => {
        // Reset state
        selectedFile = null;
        fileInput.value = '';
        imagePreview.src = '';
        imagePreview.classList.add('hidden');
        analyzeBtn.disabled = true;
        
        // Reset Confidence Bar
        document.getElementById('res-confidence-fill').style.width = '0%';

        // UI Transition back to Input
        resultsSection.classList.add('hidden');
        
        // Remove animation classes and re-add to re-trigger animations
        inputSection.classList.remove('fade-in');
        void inputSection.offsetWidth; // Trigger reflow
        inputSection.classList.add('fade-in');
        
        inputSection.classList.remove('hidden');
    });
});
