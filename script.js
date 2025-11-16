// sign-up.js

document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("form");

  form.addEventListener("submit", (event) => {
    event.preventDefault(); // Prevent the default page reload

    // Collect all form values
    const userData = {
      username: document.querySelector('input[placeholder="Username"]').value.trim(),
      name: document.querySelector('input[placeholder="Name"]').value.trim(),
      surname: document.querySelector('input[placeholder="surname"]').value.trim(),
      phone: document.querySelector('input[placeholder="Phone number"]').value.trim(),
      password: document.querySelector('input[placeholder="New password"]').value,
      confirmPassword: document.querySelector('input[placeholder="confirm password"]').value,
      email: document.querySelector('input[placeholder="e-mail address"]').value.trim(),
      dateOfBirth: document.getElementById("dob").value,
      gender: document.querySelectorAll("select")[0].value,
      country: document.querySelectorAll("select")[1].value,
      confirmed: document.querySelector('input[type="checkbox"]').checked,
    };

    // Basic validation
    if (!userData.username || !userData.password || !userData.email) {
      alert("Please fill in all required fields.");
      return;
    }

    if (userData.password !== userData.confirmPassword) {
      alert("Passwords do not match!");
      return;
    }

    if (!userData.confirmed) {
      alert("Please confirm your agreement before signing up.");
      return;
    }

    // Log data (simulate saving to database)
    console.log("User Registered:", userData);

    // Optional: Save to local storage (temporary)
    let users = JSON.parse(localStorage.getItem("users")) || [];
    users.push(userData);
    localStorage.setItem("users", JSON.stringify(users));

    // Confirmation message
    alert("Sign-up successful! Redirecting to Sign In page...");
    window.location.href = "sign-in.html";
  });
});
