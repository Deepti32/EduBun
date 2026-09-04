import { NavLink, Route, Routes, useParams } from 'react-router-dom'
import { courses } from './data/courses.js'
import { useStudent } from './context/StudentContext.jsx'
import './App.css'

function Layout({ children }) {
  const student = useStudent()

  return (
    <div className="app-shell">
      <header className="topbar">
        <NavLink className="brand" to="/">NORTHSTAR <span>/</span> ACADEMY</NavLink>
        <nav aria-label="Main navigation">
          <NavLink className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'} to="/">Home</NavLink>
          <NavLink className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'} to="/courses">Courses</NavLink>
          <NavLink className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'} to="/about">About</NavLink>
        </nav>
        <div className="student-chip" title="Shared student information">
          <span className="avatar">{student.name.charAt(0)}</span>
          <span>{student.name}</span>
        </div>
      </header>
      <div className="content-wrap">{children}</div>
      <footer><span>Northstar Academy</span><span>Learn with direction.</span></footer>
    </div>
  )
}

function Home() {
  const student = useStudent()
  return (
    <section className="hero page-enter">
      <div className="hero-copy">
        <p className="kicker">Student course management · {student.semester}</p>
        <h1>Make your next<br /><em>move count.</em></h1>
        <p className="hero-text">A clear place to discover focused courses, follow your progress, and shape the work ahead.</p>
        <NavLink className="primary-button" to="/courses">Explore courses <span>↗</span></NavLink>
      </div>
      <aside className="profile-panel">
        <div className="panel-label">Current learner</div>
        <div className="profile-name">{student.name}</div>
        <div className="profile-program">{student.program}</div>
        <div className="profile-stats"><div><strong>{student.credits}</strong><span>credits earned</span></div><div><strong>03</strong><span>courses open</span></div></div>
      </aside>
    </section>
  )
}

function Courses() {
  const student = useStudent()
  return (
    <section className="page-enter page-section">
      <div className="section-heading"><div><p className="kicker">Your learning path</p><h1>Course catalogue</h1></div><p className="section-note">Hi {student.name.split(' ')[0]}, find a course that moves you forward.</p></div>
      <div className="course-grid">{courses.map((course, index) => <CourseCard key={course.id} course={course} index={index} />)}</div>
    </section>
  )
}

function CourseCard({ course, index }) {
  return <NavLink className={`course-card ${course.accent}`} to={`/course/${course.id}`}><div className="course-top"><span>{course.code}</span><span>0{index + 1}</span></div><div className="course-number">{String(index + 1).padStart(2, '0')}</div><h2>{course.title}</h2><p>{course.description}</p><div className="course-bottom"><span>{course.category}</span><span>{course.duration} ↗</span></div></NavLink>
}

function CourseDetail() {
  const student = useStudent()
  const { id } = useParams()
  const course = courses.find((item) => item.id === id)
  if (!course) return <section className="page-section"><h1>Course not found</h1><NavLink className="text-link" to="/courses">Back to courses</NavLink></section>
  return <section className="detail-page page-enter"><NavLink className="back-link" to="/courses">← All courses</NavLink><p className="kicker">{course.code} · {course.category}</p><h1>{course.title}</h1><p className="detail-description">{course.description}</p><div className="detail-layout"><div><h2>What you will explore</h2><ul><li>Practical weekly projects</li><li>Mentor-led studio sessions</li><li>A portfolio-ready final piece</li></ul></div><aside className="enrol-panel"><span>Ready when you are</span><strong>{student.name}</strong><button type="button">Add to learning plan <span>+</span></button></aside></div></section>
}

function About() {
  return <section className="about-page page-enter page-section"><p className="kicker">The Northstar approach</p><h1>Direction makes<br /><em>progress visible.</em></h1><div className="about-grid"><p>Northstar is a student-first learning space for people who want useful skills, thoughtful guidance, and room to make meaningful work.</p><p>Our catalogue stays intentionally focused. Each course is built around practice, feedback, and a clear outcome you can carry into your next chapter.</p></div></section>
}

function App() {
  return <Layout><Routes><Route path="/" element={<Home />} /><Route path="/courses" element={<Courses />} /><Route path="/course/:id" element={<CourseDetail />} /><Route path="/about" element={<About />} /></Routes></Layout>
}

export default App
