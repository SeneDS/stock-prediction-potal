import React from 'react'
import Button from './button.jsx'

const Header = () => {
  return (
    <nav className="navbar container d-flex justify-content-between align-items-start pt-3 pb-3">
      <a className="navbar-brand text-light mb-0 h1" href="">
        Stock Prediction Portal
      </a>
      <div className="d-flex align-items-center">
        <Button text="Login" class="btn-outline-info" />
        <Button text="Register" class="btn-info" />

      </div>
    </nav>
  )
}

export default Header
