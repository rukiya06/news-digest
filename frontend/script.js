document
  .getElementById("newsForm")
  .addEventListener("submit", async function (e) {
    e.preventDefault();

    const data = {
      email: document.getElementById("email").value,
      topic: document.getElementById("topics").value,
      region: document.getElementById("region").value,
      frequency: document.getElementById("frequency").value,
    };

    const response = await fetch("http://127.0.0.1:5000/subscribe", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });

    const result = await response.json();
    alert(result.message);
  });
