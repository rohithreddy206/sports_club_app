// ---- Captcha (Backend) ----
let captchaId = null;
async function fetchCaptcha() {
  try {
    const res = await fetch("/generate_captcha"); // changed to relative
    const data = await res.json();
    document.getElementById("captchaText").textContent = data.captcha;
    captchaId = data.captcha_id;
  } catch (err) {
    document.getElementById("captchaText").textContent = "ERR";
    captchaId = null;
  }
}
fetchCaptcha();

// Added: enforce mobile input rules (10 digits, starts 5-9)
const mobileInput = document.getElementById('mobile');
if (mobileInput) {
  mobileInput.addEventListener('input', () => {
    let v = mobileInput.value.replace(/\D/g, ''); // digits only
    if (v.length > 10) v = v.slice(0, 10);
    if (v && !/[5-9]/.test(v[0])) v = v.slice(1); // remove invalid first digit
    mobileInput.value = v;
  });
}

// ---- Helper: Validate Email ----
function isValidEmail(email) {
  return /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email);
}

// ---- Helper: Validate File ----
function isValidFile(file) {
  if (!file) return false;
  const allowedTypes = [
    "image/jpeg",
    "image/png",
    "image/jpg",
    "application/pdf",
  ];
  return allowedTypes.includes(file.type);
}

// ---- OTP sender (Backend) ----
document.getElementById("sendOtpBtn").addEventListener("click", async () => {
  const mobile = document.getElementById("mobile").value;
  if (!/^[5-9]\d{9}$/.test(mobile)) { // updated regex
    alert("Enter a valid 10-digit mobile (starts 5-9).");
    return;
  }
  try {
    const res = await fetch("/send_otp", { // changed to relative
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ contact: mobile, method: "sms" }),
    });
    const data = await res.json();
    if (data.success) {
      alert("OTP sent to your mobile number.");
      document.getElementById("otp").focus();
    } else {
      alert("Failed to send OTP. Try again.");
    }
  } catch (err) {
    alert("Error sending OTP. Backend may not be running.");
  }
});

// ---- Registration Form Validation ----
document
  .getElementById("registerForm")
  .addEventListener("submit", async (e) => {
    e.preventDefault();
    const msg = document.getElementById("msg");
    msg.style.color = "#d00";
    msg.textContent = "";

    // First Name
    const firstName = document.getElementById("firstName").value.trim();
    if (!/^[A-Za-z]{2,}$/.test(firstName)) {
      msg.textContent = "Enter a valid first name (letters only, min 2).";
      return;
    }
    // Last Name
    const lastName = document.getElementById("lastName").value.trim();
    if (!/^[A-Za-z]{2,}$/.test(lastName)) {
      msg.textContent = "Enter a valid last name (letters only, min 2).";
      return;
    }
    // Email
    const email = document.getElementById("email").value.trim();
    if (!isValidEmail(email)) {
      msg.textContent = "Enter a valid email address.";
      return;
    }
    // Email ID
    const emailId = document.getElementById("emailId").value.trim();
    if (!isValidEmail(emailId)) {
      msg.textContent = "Enter a valid Email ID.";
      return;
    }
    // Date of Birth check (18+)
    const dob = new Date(document.getElementById("dob").value);
    const age = (Date.now() - dob.getTime()) / (365.25 * 24 * 60 * 60 * 1000);
    if (isNaN(age) || age < 18) {
      msg.textContent = "You must be at least 18 years old.";
      return;
    }
    // Gender
    const gender = document.getElementById("gender").value;
    if (!gender) {
      msg.textContent = "Please select your gender.";
      return;
    }
    // Mobile
    const mobile = document.getElementById("mobile").value.trim();
    if (!/^[5-9]\d{9}$/.test(mobile)) {
      msg.textContent = "Enter a valid 10-digit mobile (starts 5-9).";
      return;
    }
    // Sport Preference
    const sportPreference = document.getElementById("sportPreference").value;
    if (!sportPreference) {
      msg.textContent = "Please select your sport preference.";
      return;
    }
    // Membership Type
    const membershipType = document.getElementById("membershipType").value;
    if (!membershipType) {
      msg.textContent = "Please select your membership type.";
      return;
    }
    // Emergency Contact (optional but if provided, must be valid)
    const emergencyContact = document.getElementById("emergencyContact").value.trim();
    if (emergencyContact && !/^[5-9]\d{9}$/.test(emergencyContact)) {
      msg.textContent = "Enter a valid emergency contact number (10 digits, starts 5-9).";
      return;
    }
    // Added: password & confirm password validation
    const regPassword = document.getElementById("regPassword").value;
    const confirmPassword = document.getElementById("confirmPassword").value;
    if (regPassword.length < 8) {
      msg.textContent = "Password must be at least 8 characters.";
      return;
    }
    if (regPassword !== confirmPassword) {
      msg.textContent = "Passwords do not match.";
      return;
    }
    // File upload
    const idFile = document.getElementById("idFile").files[0];
    if (!isValidFile(idFile)) {
      msg.textContent = "Upload a valid ID proof (jpg, png, pdf).";
      return;
    }
    // Captcha check (Backend)
    const captchaInput = document.getElementById("captchaInput").value.trim();
    let captchaValid = false;
    try {
      // We'll validate captcha as part of registration API, so just check input present here
      if (!captchaInput || !captchaId) throw new Error();
      captchaValid = true;
    } catch (err) {
      msg.textContent = "Captcha error. Try refreshing the page.";
      fetchCaptcha();
      return;
    }
    // OTP check (Backend)
    const otp = document.getElementById("otp").value;
    let otpValid = false;
    try {
      const res = await fetch("/verify_otp", { // changed to relative
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ contact: mobile, otp }),
      });
      otpValid = (await res.json()).success;
    } catch (err) {
      msg.textContent = "Error verifying OTP. Backend may not be running.";
      return;
    }
    if (!otpValid) {
      msg.textContent = "Invalid OTP.";
      return;
    }

    // Registration (Backend) - First create user account, then save membership details
    try {
      // Step 1: Create user account
      const regRes = await fetch("/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email,
          password: regPassword,
          captcha: captchaInput,
          captcha_id: captchaId,
        }),
      });
      const regData = await regRes.json();
      
      if (regData.success) {
        // Step 2: Save membership details
        const membershipRes = await fetch("/submit_membership", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            first_name: firstName,
            last_name: lastName,
            email: email,
            phone: mobile,
            date_of_birth: document.getElementById("dob").value,
            sport_preference: document.getElementById("sportPreference").value,
            membership_type: document.getElementById("membershipType").value,
            emergency_contact: document.getElementById("emergencyContact").value,
            address: document.getElementById("address").value
          }),
        });
        const membershipData = await membershipRes.json();
        
        if (membershipData.success) {
          msg.style.color = "green";
          msg.textContent = "Registration and membership application successful!";
          e.target.reset();
          fetchCaptcha();
        } else {
          msg.style.color = "orange";
          msg.textContent = "User account created, but membership details failed: " + membershipData.message;
          fetchCaptcha();
        }
      } else {
        msg.textContent = regData.message || "Registration failed.";
        fetchCaptcha();
      }
    } catch (err) {
      msg.textContent = "Registration error. Backend may not be running.";
      fetchCaptcha();
    }
  });

// ---- Login Form Authentication ----
document.getElementById("loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const loginMsg = document.getElementById("loginMsg");
  loginMsg.style.color = "#d00";
  loginMsg.textContent = "";
  const email = document.getElementById("loginEmail").value.trim();
  const password = document.getElementById("loginPassword").value;
  if (!isValidEmail(email)) {
    loginMsg.textContent = "Enter a valid email.";
    return;
  }
  if (!password || password.length < 4) {
    loginMsg.textContent = "Enter a valid password or OTP.";
    return;
  }
  try {
    const res = await fetch("/login", { // changed to relative
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    const data = await res.json();
    if (data.success) {
      loginMsg.style.color = "green";
      loginMsg.textContent = "Login successful!";
      e.target.reset();
    } else {
      loginMsg.textContent = data.message || "Login failed.";
    }
  } catch (err) {
    loginMsg.textContent = "Login error. Backend may not be running.";
  }
});
