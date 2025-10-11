import './App.css';
import './CSS/style.css';
import Main from './components/main.jsx';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Register from './components/register.jsx';
import Login from './components/login.jsx';
import Header from './components/header.jsx';
import Footer from './components/footer.jsx';
import AuthProvider from './AuthProvider.jsx';
import Dashboard from './components/dashboard/dashbord.jsx'; // garde si ton fichier s'appelle bien "dashbord.jsx"
import PrivateRoute from './privateRoute.jsx';
import PublicRoute from './publicRoute.jsx';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Header />
        <Routes>
          <Route path='/' element={<Main />} />
          <Route path='/register' element={<PublicRoute><Register /></PublicRoute>} />
          <Route path='/login' element={<PublicRoute><Login /></PublicRoute>} />
          <Route path='/dashboard' element={<PrivateRoute><Dashboard /></PrivateRoute>} />
        </Routes>
        <Footer />
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
