import React, { useContext } from 'react'
import Button from './button.jsx'
import { Link , useNavigate} from 'react-router-dom'
import { AuthContext } from '../AuthProvider.jsx'

const Header = () => {
  const {isLoggedIn, setIsLoggedIn} = useContext(AuthContext)
  const navigate = useNavigate();

  const handleLogout = ()=> {
    localStorage.removeItem('accessToken')
    localStorage.removeItem('refreshToken')
    setIsLoggedIn (false)
    navigate('/login')
  }

  return (
    <nav className="navbar container d-flex justify-content-between align-items-start pt-3 pb-3">
      <Link className="navbar-brand text-light mb-0 h1" to='/'>
        Stock Prediction Portal
      </Link>

      <div className="d-flex align-items-center">

      {isLoggedIn ? (
        <button className='btn btn-danger' onClick={handleLogout}>Logout</button>
      ) : (
      <>
      <Button text="Login" class="btn-outline-info" url="/login" />
      <Button text="Register" class="btn-info" url="/register"/>
      </>
      ) }
      

      </div>
    </nav>
  )
}

export default Header
