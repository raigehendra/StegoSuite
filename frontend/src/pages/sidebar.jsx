import { useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import './sidebar.css'

function SideBar() {
    const navigate = useNavigate()
    const location = useLocation()
    const [openMenu, setOpenMenu] = useState(null)

    const username = localStorage.getItem('username') || 'Operator'
    const email = localStorage.getItem('email') || ''

    const logout = () => {
        localStorage.removeItem('token')
        localStorage.removeItem('user_id')
        localStorage.removeItem('username')
        localStorage.removeItem('email')
        navigate('/')
    }

    return (
        <aside className="sidebar">

            <h2 className="logo">Steganography</h2>

            <nav>
                <button
                    className={location.pathname === '/homepage' ? 'active' : ''}
                    onClick={() => navigate('/homepage')}
                >
                    Dashboard
                </button>
                <div className="nav-group">
                    <button
                        className="nav-parent"
                        onClick={() =>
                            setOpenMenu(openMenu === 'hide' ? null : 'hide')
                        }
                    >
                        Hide Data
                        <span>▾</span>
                    </button>

                    {openMenu === 'hide' && (
                        <div className="submenu open">
                            <button
                                className={
                                    location.pathname === '/imagestego'
                                        ? 'active'
                                        : ''
                                }
                                onClick={() => navigate('/imagestego')}
                            >
                                Image Hide
                            </button>

                            <button
                                className={
                                    location.pathname === '/audiostego'
                                        ? 'active'
                                        : ''
                                }
                                onClick={() => navigate('/audiostego')}
                            >
                                Audio Hide
                            </button>
                        </div>
                    )}
                </div>
                <div className="nav-group">
                    <button
                        className="nav-parent"
                        onClick={() =>
                            setOpenMenu(
                                openMenu === 'extract' ? null : 'extract'
                            )
                        }
                    >
                        Extract Data
                        <span>▾</span>
                    </button>

                    {openMenu === 'extract' && (
                        <div className="submenu open">
                            <button
                                className={
                                    location.pathname === '/imagedecode'
                                        ? 'active'
                                        : ''
                                }
                                onClick={() => navigate('/imagedecode')}
                            >
                                Image Extract
                            </button>

                            <button
                                className={
                                    location.pathname === '/audiodecode'
                                        ? 'active'
                                        : ''
                                }
                                onClick={() => navigate('/audiodecode')}
                            >
                                Audio Extract
                            </button>
                        </div>
                    )}
                </div>
                <button
                    className={location.pathname === '/history' ? 'active' : ''}
                    onClick={() => navigate('/history')}
                >
                    History
                </button>
                <button
                    className={location.pathname === '/evaluate' ? 'active' : ''}
                    onClick={() => navigate('/evaluate')}
                >
                    Evaluate
                </button>

            </nav>

            <div className="sidebar-profile">
                <div className="profile-avatar">
                    {username.charAt(0).toUpperCase()}
                </div>

                <div className="profile-info">
                    <div className="profile-name">{username}</div>
                    {email && <div className="profile-email">{email}</div>}
                </div>
            </div>

            <button className="logout-btn" onClick={logout}>
                Logout
            </button>

        </aside>
    )
}

export default SideBar