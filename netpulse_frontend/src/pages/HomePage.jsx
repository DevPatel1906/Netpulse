import React from 'react'
import HeroSection from '../components/HeroSection'
import FeaturesSection from '../components/FeaturesSection'
import HowItWorksSection from '../components/HowItWorksSection'
import Footer from '../components/Footer'

const HomePage = () => {
  return (
    <div className="relative">
      {/* Content */}
      <div className="relative z-10">
        <HeroSection />
        <FeaturesSection />
        <HowItWorksSection />
        <Footer />
      </div>
    </div>
  )
}

export default HomePage
