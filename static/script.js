document.addEventListener('DOMContentLoaded', () => {
    const searchBtn = document.getElementById('searchBtn');
    const movieInput = document.getElementById('movieInput');
    const loadingState = document.getElementById('loadingState');
    const resultContainer = document.getElementById('resultContainer');
    const formattedOutput = document.getElementById('formattedOutput');
    const copyBtn = document.getElementById('copyBtn');

    const handleSearch = async () => {
        const query = movieInput.value.trim();
        if (!query) return;

        // Reset UI
        resultContainer.classList.add('hidden');
        loadingState.classList.remove('hidden');

        try {
            const response = await fetch('/api/query', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ query }),
            });

            const data = await response.json();

            loadingState.classList.add('hidden');

            if (response.ok) {
                // Formatting the output for better display if needed
                // Assuming raw text output from the agent
                formattedOutput.textContent = data.result;
                resultContainer.classList.remove('hidden');
            } else {
                formattedOutput.textContent = `Error: ${data.error || 'Something went wrong.'}`;
                resultContainer.classList.remove('hidden');
            }
        } catch (error) {
            loadingState.classList.add('hidden');
            formattedOutput.textContent = `Network Error: ${error.message}`;
            resultContainer.classList.remove('hidden');
        }
    };

    // Event Listeners
    searchBtn.addEventListener('click', handleSearch);

    movieInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleSearch();
        }
    });

    copyBtn.addEventListener('click', () => {
        const text = formattedOutput.textContent;
        navigator.clipboard.writeText(text).then(() => {
            const originalIcon = copyBtn.innerHTML;
            copyBtn.innerHTML = '<i class="fa-solid fa-check"></i>';
            setTimeout(() => {
                copyBtn.innerHTML = originalIcon;
            }, 2000);
        });
    });
});
