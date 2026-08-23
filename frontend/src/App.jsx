import { useState } from 'react'
// import reactLogo from './assets/react.svg'
// import viteLogo from './assets/vite.svg'
// import heroImg from './assets/hero.png'
import './App.css'
import {BrowserRouter,Routes,Route} from "react-router-dom"
import Llogin from "./pages/loginpage"
import Homepage from './pages/homepage'
import Rregister from "./pages/registerpage"
import ImageStego from './stego/imagestego'
import Audiostego from './stego/audiostego'
import Imagedecode from './stego/imagedecode'
import AudioDecode from './stego/audiodecode'
import EvaluatePage from './evaluation/EvaluatePage'
import History from './pages/History'
function App() {
  return (
    <>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Llogin />}/>
          <Route path="/signup" element={<Rregister />} />
          <Route path='/homepage' element={<Homepage />} />
          <Route path='/audiostego' element={<Audiostego />}/>
          <Route path='/imagestego' element={<ImageStego />} />
          <Route path='/imagedecode' element={<Imagedecode />} />
          <Route path='/audiodecode' element={<AudioDecode />} />
          <Route path='/evaluate' element={<EvaluatePage />} />
          <Route path='/history' element={<History />} />
        </Routes>
      </BrowserRouter>
    </>
  )
}

export default App
