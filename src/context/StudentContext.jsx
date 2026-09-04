import { createContext, useContext, useState } from 'react'

const StudentContext = createContext(null)

export function StudentProvider({ children }) {
  const [student] = useState({
    name: 'Aarav Mehta',
    program: 'BSc Computer Science',
    semester: 'Semester 4',
    credits: 42,
  })

  return <StudentContext.Provider value={student}>{children}</StudentContext.Provider>
}

export function useStudent() {
  const student = useContext(StudentContext)

  if (!student) {
    throw new Error('useStudent must be used inside StudentProvider')
  }

  return student
}
