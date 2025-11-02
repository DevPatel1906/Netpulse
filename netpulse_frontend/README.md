# NetPulse Frontend

A modern React application for AI-powered brand monitoring and sentiment analysis.

## 🏗️ Project Structure

```
src/
├── components/           # Reusable UI components
│   ├── HexagonBackground.jsx    # Background pattern component
│   ├── Header.jsx               # Navigation header
│   ├── HeroSection.jsx          # Landing page hero section
│   ├── FeaturesSection.jsx      # Features showcase
│   ├── HowItWorksSection.jsx    # How it works section
│   ├── Footer.jsx               # Site footer
│   ├── DashboardLayout.jsx      # Dashboard layout with sidebar
│   └── AppShell.jsx             # Conditional header/footer wrapper
├── pages/                # Page components
│   ├── HomePage.jsx             # Landing page
│   ├── ContactPage.jsx          # Contact form page
│   ├── SignInPage.jsx           # Sign in page
│   └── SignUpPage.jsx           # Sign up page
├── contexts/             # React contexts (future use)
├── hooks/                # Custom React hooks (future use)
├── utils/                # Utility functions (future use)
├── data/                 # Data files (future use)
├── App.jsx               # Main application component
└── index.css             # Global styles and Tailwind utilities
```

## 🚀 Features

### Landing Page
- **Hero Section**: Animated hero with background image
- **Features Section**: Interactive flip cards with animations
- **How It Works**: 3-step process with floating animations
- **Responsive Design**: Mobile-first approach with Tailwind CSS

### Dashboard
- **Main Dashboard**: Overview with stats and trending topics chart
- **Sentiment Analysis**: Sentiment by source charts and mentions
- **Trend Tracker**: Trending topics and emotion breakdown
- **Alerts Center**: Urgency and crisis alerts management
- **User Profile**: User information and preferences

### Authentication
- **Sign In**: User authentication form
- **Sign Up**: User registration form
- **Contact**: Contact form for inquiries

## 🛠️ Technologies

- **React 18** - Modern React with hooks
- **Tailwind CSS** - Utility-first CSS framework
- **Framer Motion** - Animation library
- **React Router DOM** - Client-side routing
- **Lucide React** - Icon library
- **Recharts** - Chart components

## 📱 Responsive Design

- Mobile-first approach
- Breakpoints: sm (640px), md (768px), lg (1024px), xl (1280px)
- Touch-friendly interactions
- Optimized for all screen sizes

## 🎨 Design System

### Colors
- **Primary**: Blue (#3B82F6)
- **Secondary**: Indigo (#6366F1)
- **Success**: Green (#10B981)
- **Warning**: Yellow (#F59E0B)
- **Error**: Red (#EF4444)
- **Neutral**: Gray scale (#F9FAFB to #111827)

### Typography
- **Headings**: Large, bold text with proper hierarchy
- **Body**: Readable text with good contrast
- **Fonts**: System fonts with fallbacks

### Components
- **Cards**: Rounded corners with subtle shadows
- **Buttons**: Consistent styling with hover effects
- **Forms**: Clean inputs with focus states
- **Navigation**: Intuitive menu structure

## 🔧 Development

### Prerequisites
- Node.js 16+ 
- npm or yarn

### Installation
```bash
npm install
```

### Development Server
```bash
npm run dev
```

### Build
```bash
npm run build
```

### Preview Build
```bash
npm run preview
```

## 📁 Component Architecture

### Component Structure
Each component follows a consistent pattern:
- **Imports**: React, hooks, and dependencies
- **Component Definition**: Functional component with props
- **State Management**: Local state with useState/useEffect
- **Rendering**: JSX with Tailwind classes
- **Export**: Default export

### Props and State
- **Props**: Used for configuration and data passing
- **State**: Local component state for UI interactions
- **Context**: Global state management (when needed)

### Styling
- **Tailwind CSS**: Utility classes for styling
- **Custom CSS**: Minimal custom styles in index.css
- **Responsive**: Mobile-first responsive design
- **Animations**: Framer Motion for smooth interactions

## 🚦 Routing

### Route Structure
- `/` - Landing page
- `/contact` - Contact form
- `/login` - Sign in page
- `/signup` - Sign up page
- `/dashboard` - Main dashboard
- `/dashboard/sentiment` - Sentiment analysis
- `/dashboard/trends` - Trend tracking
- `/dashboard/alerts` - Alerts center
- `/dashboard/user` - User profile

### Navigation
- **Header Navigation**: Smooth scroll to sections
- **Dashboard Navigation**: Sidebar with icons
- **Breadcrumbs**: Clear navigation hierarchy

## 🎭 Animations

### Animation Types
- **Entrance**: Fade in and slide up effects
- **Hover**: Scale, shadow, and color transitions
- **Scroll**: Intersection Observer animations
- **Background**: Floating elements and gradients

### Performance
- **Optimized**: Uses transform and opacity for smooth animations
- **Reduced Motion**: Respects user preferences
- **Lazy Loading**: Components animate when in viewport

## 🔒 Security

### Best Practices
- **Input Validation**: Form validation and sanitization
- **XSS Prevention**: Safe rendering of user content
- **CSRF Protection**: Token-based form submission
- **Secure Headers**: Proper HTTP security headers

## 📊 Data Management

### Mock Data
- **Charts**: Sample data for development
- **User Data**: Mock user profiles and preferences
- **Alerts**: Sample alert scenarios

### Future Implementation
- **API Integration**: Real-time data fetching
- **State Management**: Redux or Zustand
- **Caching**: Data persistence and optimization

## 🧪 Testing

### Testing Strategy
- **Unit Tests**: Component testing with Jest/React Testing Library
- **Integration Tests**: Page and feature testing
- **E2E Tests**: End-to-end user journey testing

### Test Coverage
- **Components**: All major components tested
- **Pages**: Page-level functionality tested
- **Routing**: Navigation and routing tested

## 🚀 Deployment

### Build Process
- **Optimization**: Minified and optimized build
- **Assets**: Optimized images and fonts
- **Bundle**: Tree-shaking and code splitting

### Hosting
- **Static Hosting**: Netlify, Vercel, or similar
- **CDN**: Global content delivery
- **SSL**: HTTPS encryption

## 🤝 Contributing

### Development Workflow
1. **Fork** the repository
2. **Create** a feature branch
3. **Develop** with consistent coding standards
4. **Test** thoroughly
5. **Submit** a pull request

### Code Standards
- **ESLint**: Consistent code formatting
- **Prettier**: Automatic code formatting
- **TypeScript**: Type safety (future implementation)
- **Documentation**: Clear component documentation

## 📈 Performance

### Optimization
- **Code Splitting**: Route-based code splitting
- **Lazy Loading**: Component lazy loading
- **Image Optimization**: WebP and responsive images
- **Bundle Analysis**: Regular bundle size monitoring

### Metrics
- **Lighthouse**: Performance, accessibility, SEO
- **Core Web Vitals**: LCP, FID, CLS
- **Bundle Size**: JavaScript and CSS optimization

## 🔮 Future Enhancements

### Planned Features
- **Dark Mode**: Theme switching capability
- **Internationalization**: Multi-language support
- **Progressive Web App**: Offline functionality
- **Advanced Analytics**: Enhanced data visualization

### Technical Improvements
- **TypeScript**: Full type safety
- **Storybook**: Component documentation
- **Testing**: Comprehensive test coverage
- **CI/CD**: Automated deployment pipeline

## 📞 Support

For questions and support:
- **Issues**: GitHub issue tracker
- **Documentation**: Inline code documentation
- **Community**: Developer community forums

---

**NetPulse Frontend** - Built with modern React practices and a focus on user experience.
