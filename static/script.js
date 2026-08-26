document.getElementById('search-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const url = document.getElementById('url').value;
    const phrase = document.getElementById('phrase').value;
    
    const btn = document.getElementById('submit-btn');
    const btnText = btn.querySelector('.btn-text');
    const spinner = btn.querySelector('.spinner');
    
    const statusContainer = document.getElementById('status-container');
    const resultCard = document.getElementById('result-card');
    const errorCard = document.getElementById('error-card');
    
    // UI Reset & Loading State
    btn.disabled = true;
    btnText.textContent = "Processing...";
    spinner.classList.remove('hidden');
    
    statusContainer.classList.remove('hidden');
    resultCard.classList.add('hidden');
    errorCard.classList.add('hidden');
    
    try {
        const response = await fetch('/api/search', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url, phrase })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'An unknown error occurred.');
        }
        
        // Success: Render results
        document.getElementById('res-time').textContent = data.timestamp;
        
        // Bust the cache by appending timestamp to image URL
        // (prevents the browser from showing an old target_frame.jpg)
        const imageUrl = data.image_url + "?t=" + new Date().getTime();
        document.getElementById('res-image').src = imageUrl;
        
        document.getElementById('res-text').textContent = `"${data.text}"`;
        document.getElementById('res-frame').textContent = `${data.frame} (at ${data.fps} FPS)`;
        document.getElementById('res-proc').textContent = `${data.processing_time_sec}s`;
        
        resultCard.classList.remove('hidden');
        
    } catch (err) {
        document.getElementById('error-text').textContent = err.message;
        errorCard.classList.remove('hidden');
    } finally {
        // Restore UI
        btn.disabled = false;
        btnText.textContent = "Find Frame";
        spinner.classList.add('hidden');
        statusContainer.classList.add('hidden');
    }
});
