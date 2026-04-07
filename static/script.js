document.getElementById('routeForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    // Get form values
    const start = document.getElementById('start').value.trim();
    const end = document.getElementById('end').value.trim();
    const stopsInput = document.getElementById('stops').value.trim();

    // Parse stops
    const stops = stopsInput ? stopsInput.split(',').map(s => s.trim()).filter(s => s) : [];

    // Validate input
    if (!start || !end) {
        showError('Please enter both start and end locations.');
        return;
    }

    // Show loading
    showLoading();

    try {
        // Make API call
        const response = await fetch('/optimize-route', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                start: start,
                end: end,
                stops: stops
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();

        // Show result
        showResult(data.result);

    } catch (error) {
        console.error('Error:', error);
        showError('An error occurred while optimizing the route. Please try again.');
    }
});

function showLoading() {
    document.getElementById('loading').style.display = 'block';
    document.getElementById('result').style.display = 'none';
    document.getElementById('error').style.display = 'none';
    document.getElementById('submitBtn').disabled = true;
}

function showResult(result) {
    document.getElementById('loading').style.display = 'none';
    document.getElementById('result').style.display = 'block';
    document.getElementById('error').style.display = 'none';
    document.getElementById('resultContent').textContent = result;
    document.getElementById('submitBtn').disabled = false;
}

function showError(message) {
    document.getElementById('loading').style.display = 'none';
    document.getElementById('result').style.display = 'none';
    document.getElementById('error').style.display = 'block';
    document.getElementById('errorContent').textContent = message;
    document.getElementById('submitBtn').disabled = false;
}