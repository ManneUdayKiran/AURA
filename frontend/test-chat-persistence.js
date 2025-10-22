/**
 * Simple test script to verify localStorage persistence in the browser console
 * Run this in your browser's developer console to test if chat persistence is working
 */

// Test script for chat persistence
console.log("🧪 Testing Chat Persistence...");

// Import the storage service (if available in global scope)
// This assumes ChatStorageService is available or you can copy its methods

// Test data
const testMessage = {
  id: "test_" + Date.now(),
  type: "user",
  content: "This is a test message for persistence",
  timestamp: new Date().toISOString(),
  intent: "test",
};

// Test localStorage directly
console.log("1️⃣ Testing direct localStorage access...");
try {
  // Save test data
  localStorage.setItem("test_chat_persistence", JSON.stringify(testMessage));

  // Load test data
  const loaded = JSON.parse(
    localStorage.getItem("test_chat_persistence") || "{}"
  );

  if (loaded.id === testMessage.id) {
    console.log("✅ Direct localStorage test PASSED");
  } else {
    console.log("❌ Direct localStorage test FAILED");
  }

  // Clean up
  localStorage.removeItem("test_chat_persistence");
} catch (error) {
  console.error("❌ Direct localStorage test ERROR:", error);
}

// Test AURA chat storage
console.log("2️⃣ Testing AURA chat storage...");
try {
  const currentMessages = JSON.parse(
    localStorage.getItem("aura_chat_messages") || "[]"
  );
  console.log(`📊 Current AURA messages in storage: ${currentMessages.length}`);

  if (currentMessages.length > 0) {
    console.log("📝 Sample message:", currentMessages[0]);
  }

  // Check storage size
  const storageSize = JSON.stringify(currentMessages).length;
  console.log(`💾 Storage size: ${(storageSize / 1024).toFixed(1)} KB`);
} catch (error) {
  console.error("❌ AURA chat storage ERROR:", error);
}

// Test storage quota
console.log("3️⃣ Testing storage quota...");
try {
  let testData = "x";
  let size = 0;

  // Try to estimate storage limit (be careful - this could fill storage!)
  for (let i = 0; i < 20; i++) {
    testData += testData; // Double the size each time
    size = testData.length;

    try {
      localStorage.setItem("storage_test", testData);
      localStorage.removeItem("storage_test");
    } catch (quotaError) {
      console.log(
        `⚠️ Storage limit reached at approximately ${(
          size /
          1024 /
          1024
        ).toFixed(1)} MB`
      );
      break;
    }
  }

  console.log(
    `✅ Storage test completed, tested up to ${(size / 1024 / 1024).toFixed(
      1
    )} MB`
  );
} catch (error) {
  console.error("❌ Storage quota test ERROR:", error);
}

// Instructions for user
console.log(`
🔍 DEBUGGING INSTRUCTIONS:

1. Check if messages persist:
   - Type some messages in the AI Assistant
   - Navigate to another page
   - Come back to AI Assistant
   - Check if your messages are still there

2. Check browser console for logs:
   - Look for "💾 Saved X messages" logs when typing
   - Look for "📥 Loaded X messages" logs when returning

3. Manual storage check:
   localStorage.getItem('aura_chat_messages')

4. If messages don't persist:
   - Check if localStorage is enabled in your browser
   - Check if you're in incognito/private mode
   - Check browser storage settings
   - Look for JavaScript errors in console

5. Storage stats button:
   - Click the "💾 X" button in the AI Assistant header
   - It shows current storage statistics

💡 Common issues:
   - Incognito mode doesn't persist localStorage
   - Some browsers limit localStorage in file:// URLs
   - Browser storage quota exceeded
   - JavaScript errors preventing save/load
`);

console.log("🎯 Test completed! Check the logs above for any issues.");
