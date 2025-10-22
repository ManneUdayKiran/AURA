import React, { useEffect } from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import { Layout } from "antd";
import { useAppDispatch, useAppSelector } from "./hooks";
import { loginSuccess } from "./store/slices/authSlice";
import { authService } from "./services/authService";
import { ChatProvider } from "./contexts/ChatContext";

// Pages
import Dashboard from "./pages/Dashboard";
import Chat from "./pages/Chat";
import AIAssistant from "./pages/AIAssistant";
import Tasks from "./pages/Tasks";
import Calendar from "./pages/Calendar";
import Settings from "./pages/Settings";
import Profile from "./pages/Profile";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Home from "./pages/Home";

// Components
import Header from "./components/Layout/Header";
import Sidebar from "./components/Layout/Sidebar";
import ProtectedRoute from "./components/Auth/ProtectedRoute";
import SmartReminders from "./components/SmartReminders/SmartReminders";
import UserOnboarding from "./components/UserOnboarding/UserOnboarding";
import LearningDashboard from "./components/Dashboard/Dashboard";

// Knowledge Hub Components
import DocumentProcessor from "./components/DocumentProcessor";
import AITutor from "./components/AITutor";
import ProductivityDashboard from "./components/ProductivityDashboard";

const { Content } = Layout;

const App: React.FC = () => {
  const dispatch = useAppDispatch();
  const { isAuthenticated } = useAppSelector((state) => state.auth);
  const [showOnboarding, setShowOnboarding] = React.useState(false);

  // Check for existing authentication on app load
  useEffect(() => {
    const checkAuth = async () => {
      if (authService.isAuthenticated() && !authService.isTokenExpired()) {
        try {
          const userData = authService.getUserData();
          if (userData) {
            dispatch(loginSuccess(userData));

            // Check if user needs onboarding
            if (authService.needsOnboarding()) {
              setShowOnboarding(true);
            }
          }
        } catch (error) {
          console.error("Auth check failed:", error);
          authService.logout();
        }
      }
    };

    checkAuth();
  }, [dispatch]);

  // Check onboarding status when authentication changes
  useEffect(() => {
    if (isAuthenticated) {
      const needsOnboarding = authService.needsOnboarding();
      console.log("Auth status changed - needs onboarding:", needsOnboarding);
      if (needsOnboarding) {
        setShowOnboarding(true);
      } else {
        setShowOnboarding(false);
      }
    }
  }, [isAuthenticated]);

  const handleOnboardingComplete = (profileData: any) => {
    console.log("Onboarding completed:", profileData);
    authService.setOnboardingCompleted();
    setShowOnboarding(false);
  };

  const handleOnboardingSkip = () => {
    authService.setOnboardingCompleted();
    setShowOnboarding(false);
  };

  return (
    <ChatProvider>
      <Routes>
        {/* Public routes */}
        <Route
          path="/home"
          element={!isAuthenticated ? <Home /> : <Navigate to="/" replace />}
        />
        <Route
          path="/login"
          element={!isAuthenticated ? <Login /> : <Navigate to="/" replace />}
        />
        <Route
          path="/register"
          element={
            !isAuthenticated ? <Register /> : <Navigate to="/" replace />
          }
        />

        {/* Protected routes with layout */}
        <Route
          path="/*"
          element={
            <ProtectedRoute>
              <Layout className="app-layout">
                <Sidebar />
                <Layout className="main-layout">
                  <Header />
                  <Content className="main-content">
                    <Routes>
                      <Route path="/dashboard" element={<Dashboard />} />
                      <Route path="/chat" element={<Chat />} />
                      <Route path="/ai-assistant" element={<AIAssistant />} />
                      <Route path="/tasks" element={<Tasks />} />
                      <Route path="/calendar" element={<Calendar />} />
                      <Route
                        path="/smart-reminders"
                        element={<SmartReminders />}
                      />
                      {/* Removed ProductivityHeatmaps, TaskOrchestrator, PredictiveAnalytics routes */}
                      <Route
                        path="/learning-hub"
                        element={<LearningDashboard />}
                      />

                      {/* Knowledge Hub Routes */}
                      <Route
                        path="/knowledge-hub"
                        element={<DocumentProcessor />}
                      />
                      <Route path="/ai-tutor" element={<AITutor />} />
                      <Route
                        path="/productivity-hub"
                        element={<ProductivityDashboard />}
                      />

                      <Route path="/settings" element={<Settings />} />
                      <Route path="/profile" element={<Profile />} />
                      <Route path="/" element={<Dashboard />} />
                      <Route
                        path="*"
                        element={<Navigate to="/dashboard" replace />}
                      />
                    </Routes>
                  </Content>
                </Layout>
              </Layout>
            </ProtectedRoute>
          }
        />

        {/* Default redirect for unauthenticated users */}
        <Route
          path="/"
          element={
            !isAuthenticated ? (
              <Navigate to="/home" replace />
            ) : (
              <Navigate to="/dashboard" replace />
            )
          }
        />
      </Routes>

      {/* User Onboarding Modal */}
      {isAuthenticated && (
        <UserOnboarding
          visible={showOnboarding}
          onComplete={handleOnboardingComplete}
          onSkip={handleOnboardingSkip}
        />
      )}
    </ChatProvider>
  );
};

export default App;
