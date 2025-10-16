import { render, screen } from '@testing-library/react'
import Home from '../src/app/page'

describe('Home Page', () => {
  it('renders the main heading', () => {
    render(<Home />)
    const heading = screen.getByRole('heading', { level: 1 })
    expect(heading).toBeInTheDocument()
  })

  it('renders without crashing', () => {
    render(<Home />)
    expect(screen.getByText(/Get started by editing/i)).toBeInTheDocument()
  })
})
