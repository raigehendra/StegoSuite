import API_BASE_URL from "../config";
// import ImgIcon from '../assets/imageicon.png'
// import AudioIcon from '../assets/audio.png'
// import RightArrow from '../assets/right-arrow.png'
// import { useNavigate } from 'react-router-dom'
// import './homepage.css'
// import SideBar from './sidebar'
// function Dashboard(){
//     const navigate=useNavigate()
//     return(
//         <div>
//             {/* <SideBar /> */}
//             <div className="cards">
//                 <div className="images">
//                     <img src={ImgIcon} alt='Image Icon'/>
//                     <h2>New image operation </h2>
//                     <p>Embed or extract with DWT</p>
//                     <button onClick={()=> navigate('/imagestego')}>Start
//                         <img src={RightArrow} alt='right arrow '/>
//                     </button>
//                 </div>
//                 <div className="audios">
//                     <img src={AudioIcon} alt='Audio Icon'/>
//                     <h2>New audio opperation </h2>
//                     <p>Embed or extract with LSB</p>
//                     <button onClick={()=>navigate('/audiostego')}>Start
//                         <img src={RightArrow} alt='right arrow '/>
//                     </button>
//                 </div>
//                 <div className='decodehanamimg'>
//                     <img src={ImgIcon} alt='img icon'/>
//                     <h2>New image decode operation</h2>
//                     <p>Decode the image and find the secret message using DWT!</p>
//                     <button onClick={()=> navigate('/imagedecode')}>Start
//                         <img src={RightArrow} alt='right arrow '/>
//                     </button>
//                 </div>
//                 <div className='decodehanamaudio'>
//                     <img src={AudioIcon} alt='audio icon' />
//                     <h2>New audio decode operation</h2>
//                     <p>Decode the audio and find the secret message using LSB!</p>
//                     <button onClick={() => navigate('/audiodecode')}>Start
//                         <img src={RightArrow} alt='right arrow' />
//                     </button>
//                 </div>
//             </div>
//         </div>
//     )
// }
// export default Dashboard 
// import ImgIcon from '../assets/imageicon.png'
// import AudioIcon from '../assets/audio.png'
// import RightArrow from '../assets/right-arrow.png'
// import { useNavigate } from 'react-router-dom'
// import './homepage.css'
// import SideBar from './sidebar'

// const stats = [
//     { label: 'Payloads hidden', value: '128', trend: '+18%' },
//     { label: 'Payloads extracted', value: '94', trend: '+6%' },
//     { label: 'Integrity success rate', value: '99.2%', trend: 'stable' },
// ]

// const activity = [
//     { name: 'sunset_beach.png — hide (DWT)', meta: 'Today 14:32 · 2.1 MB' },
//     { name: 'field_recording.wav — extract (LSB)', meta: 'Today 11:07 · 8.4 MB' },
//     { name: 'passport_scan.png — hide (DWT)', meta: 'Yesterday 09:14 · 3.6 MB' },
// ]

// function Dashboard() {
//     const navigate = useNavigate()
//     return (
//         <div className="dashboard-layout">
//             <SideBar />

//             <div className="main">
//                 <div className="topbar">
//                     <div>
//                         <h2>Dashboard</h2>
//                         <p>Namaste, Operator — cover files are clean and vault is in sync.</p>
//                     </div>
//                 </div>

//                 <div className="stats">
//                     {stats.map((s) => (
//                         <div className="stat-card" key={s.label}>
//                             <span className="stat-trend">{s.trend}</span>
//                             <div className="stat-val">{s.value}</div>
//                             <div className="stat-label">{s.label}</div>
//                         </div>
//                     ))}
//                 </div>

//                 <h3 className="section-title">New operation</h3>
//                 <div className="cards">
//                     <div className="images">
//                         <img src={ImgIcon} alt='Image Icon' />
//                         <h2>New image operation </h2>
//                         <p>Embed or extract with DWT</p>
//                         <button onClick={() => navigate('/imagestego')}>Start
//                             <img src={RightArrow} alt='right arrow ' />
//                         </button>
//                     </div>
//                     <div className="audios">
//                         <img src={AudioIcon} alt='Audio Icon' />
//                         <h2>New audio opperation </h2>
//                         <p>Embed or extract with LSB</p>
//                         <button onClick={() => navigate('/audiostego')}>Start
//                             <img src={RightArrow} alt='right arrow ' />
//                         </button>
//                     </div>
//                     <div className='decodehanamimg'>
//                         <img src={ImgIcon} alt='img icon' />
//                         <h2>New image decode operation</h2>
//                         <p>Decode the image and find the secret message using DWT!</p>
//                         <button onClick={() => navigate('/imagedecode')}>Start
//                             <img src={RightArrow} alt='right arrow ' />
//                         </button>
//                     </div>
//                     <div className='decodehanamaudio'>
//                         <img src={AudioIcon} alt='audio icon' />
//                         <h2>New audio decode operation</h2>
//                         <p>Decode the audio and find the secret message using LSB!</p>
//                         <button onClick={() => navigate('/audiodecode')}>Start
//                             <img src={RightArrow} alt='right arrow' />
//                         </button>
//                     </div>
//                 </div>

//                 <h3 className="section-title">Recent activity</h3>
//                 <div className="activity-panel">
//                     {activity.map((a) => (
//                         <div className="activity-item" key={a.name}>
//                             <div className="act-body">
//                                 <div className="act-name">{a.name}</div>
//                                 <div className="act-meta">{a.meta}</div>
//                             </div>
//                             <span className="status-pill">SUCCESS</span>
//                         </div>
//                     ))}
//                 </div>
//             </div>
//         </div>
//     )
// }
// export default Dashboard
import { useEffect, useState } from 'react'
import ImgIcon from '../assets/imageicon.png'
import AudioIcon from '../assets/audio.png'
import RightArrow from '../assets/right-arrow.png'
import { useNavigate } from 'react-router-dom'
import './homepage.css'
import SideBar from './sidebar'

const OPERATION_LABEL = {
    image: { hide: 'hide (DWT)', extract: 'extract (DWT)' },
    audio: { hide: 'hide (LSB)', extract: 'extract (LSB)' },
}

function formatSize(bytes) {
    if (!bytes) return '0 KB'
    const mb = bytes / (1024 * 1024)
    if (mb >= 1) return `${mb.toFixed(1)} MB`
    return `${Math.max(1, Math.round(bytes / 1024))} KB`
}

function formatWhen(isoString) {
    const date = new Date(isoString)
    const now = new Date()

    const timeZone = 'Asia/Kathmandu'
    const time = date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', hour12: true, timeZone })

    const dateInNPT = date.toLocaleDateString('en-CA', { timeZone })
    const nowInNPT = now.toLocaleDateString('en-CA', { timeZone })

    const yesterday = new Date(now)
    yesterday.setDate(now.getDate() - 1)
    const yesterdayInNPT = yesterday.toLocaleDateString('en-CA', { timeZone })

    if (dateInNPT === nowInNPT) return `Today ${time}`
    if (dateInNPT === yesterdayInNPT) return `Yesterday ${time}`
    return `${date.toLocaleDateString('en-GB', { timeZone })} ${time}`
}

function Dashboard() {
    const navigate = useNavigate()
    const [username, setUsername] = useState('Operator')
    const [history, setHistory] = useState([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')

    useEffect(() => {
        const userId = localStorage.getItem('user_id')
        const storedName = localStorage.getItem('username')

        if (!userId) {
            navigate('/')
            return
        }
        if (storedName) setUsername(storedName)

        fetch(`${API_BASE_URL}/history/${userId}`)
            .then((res) => res.json())
            .then((data) => setHistory(data.history || []))
            .catch(() => setError("Couldn't load your history right now."))
            .finally(() => setLoading(false))
    }, [navigate])

    const hiddenCount = history.filter((h) => h.operation === 'hide' && h.status === 'success').length
    const extractedCount = history.filter((h) => h.operation === 'extract' && h.status === 'success').length
    const successCount = history.filter((h) => h.status === 'success').length
    const successRate = history.length ? Math.round((successCount / history.length) * 1000) / 10 : 100

    const stats = [
        { label: 'Payloads hidden', value: hiddenCount },
        { label: 'Payloads extracted', value: extractedCount },
        { label: 'Integrity success rate', value: `${successRate}%` },
    ]

    return (
        <div className="dashboard-layout">
            <SideBar />

            <div className="main">
                <div className="topbar">
                    <div>
                        <h2>Dashboard</h2>
                        <p>Namaste, {username} — cover files are clean and vault is in sync.</p>
                    </div>
                </div>

                <div className="stats">
                    {stats.map((s) => (
                        <div className="stat-card" key={s.label}>
                            <div className="stat-val">{s.value}</div>
                            <div className="stat-label">{s.label}</div>
                        </div>
                    ))}
                </div>

                <h3 className="section-title">New operation</h3>
                <div className="cards">
                    <div className="images" onClick={() => navigate('/imagestego')} style={{ cursor: 'pointer' }}>
                        <img src={ImgIcon} alt='Image Icon' />
                        <h2>New image operation </h2>
                        <p>Embed or extract with DWT</p>
                        <button onClick={(e) => { e.stopPropagation(); navigate('/imagestego') }}>Start
                            <img src={RightArrow} alt='right arrow ' />
                        </button>
                    </div>
                    <div className="audios" onClick={() => navigate('/audiostego')} style={{ cursor: 'pointer' }}>
                        <img src={AudioIcon} alt='Audio Icon' />
                        <h2>New audio opperation </h2>
                        <p>Embed or extract with LSB</p>
                        <button onClick={(e) => { e.stopPropagation(); navigate('/audiostego') }}>Start
                            <img src={RightArrow} alt='right arrow ' />
                        </button>
                    </div>
                    <div className='decodehanamimg' onClick={() => navigate('/imagedecode')} style={{ cursor: 'pointer' }}>
                        <img src={ImgIcon} alt='img icon' />
                        <h2>New image decode operation</h2>
                        <p>Decode the image and find the secret message using DWT!</p>
                        <button onClick={(e) => { e.stopPropagation(); navigate('/imagedecode') }}>Start
                            <img src={RightArrow} alt='right arrow ' />
                        </button>
                    </div>
                    <div className='decodehanamaudio' onClick={() => navigate('/audiodecode')} style={{ cursor: 'pointer' }}>
                        <img src={AudioIcon} alt='audio icon' />
                        <h2>New audio decode operation</h2>
                        <p>Decode the audio and find the secret message using LSB!</p>
                        <button onClick={(e) => { e.stopPropagation(); navigate('/audiodecode') }}>Start
                            <img src={RightArrow} alt='right arrow' />
                        </button>
                    </div>
                </div>

                <h3 className="section-title">Recent activity</h3>
                <div className="activity-panel">
                    {loading && <div className="activity-item"><div className="act-body"><div className="act-name">Loading...</div></div></div>}

                    {!loading && error && (
                        <div className="activity-item"><div className="act-body"><div className="act-name">{error}</div></div></div>
                    )}

                    {!loading && !error && history.length === 0 && (
                        <div className="activity-item">
                            <div className="act-body">
                                <div className="act-name">No operations yet</div>
                                <div className="act-meta">Hide or extract a payload to see it show up here</div>
                            </div>
                        </div>
                    )}

                    {!loading && !error && history.map((h) => (
                        <div className="activity-item" key={h._id}>
                            <div className="act-body">
                                <div className="act-name">
                                    {h.filename} — {OPERATION_LABEL[h.media_type]?.[h.operation] || h.operation}
                                </div>
                                <div className="act-meta">{formatWhen(h.timestamp)} · {formatSize(h.size)}</div>
                            </div>
                            <span className={`status-pill ${h.status === 'failed' ? 'status-failed' : ''}`}>
                                {h.status === 'success' ? 'SUCCESS' : 'FAILED'}
                            </span>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    )
}
export default Dashboard