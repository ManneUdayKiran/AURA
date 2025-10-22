// Quick auth status check - run this in browser console
console.log("=== AUTHENTICATION DEBUG ===");
console.log("Token:", localStorage.getItem("authToken"));
console.log("User Data:", localStorage.getItem("userData"));
console.log("Refresh Token:", localStorage.getItem("refreshToken"));

// Try to make a simple authenticated request
fetch("http://localhost:8000/api/v1/auth/me", {
  headers: {
    Authorization: `Bearer ${localStorage.getItem("authToken")}`,
    "Content-Type": "application/json",
  },
})
  .then((response) => {
    console.log("Auth ME Status:", response.status);
    return response.json();
  })
  .then((data) => {
    console.log("Auth ME Response:", data);
  })
  .catch((error) => {
    console.log("Auth ME Error:", error);
  });

// Try calendar endpoint
fetch("http://localhost:8000/api/v1/calendar/events", {
  headers: {
    Authorization: `Bearer ${localStorage.getItem("authToken")}`,
    "Content-Type": "application/json",
  },
})
  .then((response) => {
    console.log("Calendar Events Status:", response.status);
    return response.json();
  })
  .then((data) => {
    console.log("Calendar Events Response:", data);
  })
  .catch((error) => {
    console.log("Calendar Events Error:", error);
  });
