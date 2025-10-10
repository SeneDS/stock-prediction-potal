import React from 'react'
import Button from './button.jsx'
import { Link } from 'react-router-dom'

const Header = () => {
  return (
    <nav className="navbar container d-flex justify-content-between align-items-start pt-3 pb-3">
      <Link className="navbar-brand text-light mb-0 h1" to='/'>
        Stock Prediction Portal
      </Link>
      <div className="d-flex align-items-center">
        <Button text="Login" class="btn-outline-info" url="/login" />
        <Button text="Register" class="btn-info" url="/register"/>

      </div>
    </nav>
  )
}

export default Header
