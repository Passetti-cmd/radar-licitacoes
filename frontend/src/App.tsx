// src/App.tsx
import { Routes, Route } from "react-router-dom";
import Login from "./pages/login";
import Dashboard from "./pages/dashboard";
import Profile from "./pages/profile";
import Keywords from "./pages/keywords";
import Filtros from "./pages/filtros";
import PrivateRoute from "./components/privateroute";
import Register from "./pages/register";

function App() {
  return (
    <Routes>
      <Route path="/" element={<Login />} />
      <Route
        path="/dashboard"
        element={
          <PrivateRoute>
            <Dashboard />
          </PrivateRoute>
        }
      />
      <Route
        path="/profile"
        element={
          <PrivateRoute>
            <Profile />
          </PrivateRoute>
        }
      />
      <Route
        path="/keywords"
        element={
          <PrivateRoute>
            <Keywords />
          </PrivateRoute>
        }
      />
      <Route
        path="/filtros"
        element={
          <PrivateRoute>
            <Filtros />
          </PrivateRoute>
        }
      />
      <Route path="/register" element={<Register />} />
    </Routes>
  );
}

export default App;
