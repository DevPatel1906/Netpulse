import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { CheckCircle } from 'lucide-react';

const ContactPage = () => {
  const { user, isAuthenticated } = useAuth();
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    subject: '',
    message: ''
  });
  const [isLoading, setIsLoading] = useState(false);
  const [showSuccess, setShowSuccess] = useState(false);
  const [errors, setErrors] = useState({});

  // Auto-fill form when user is logged in
  useEffect(() => {
    if (isAuthenticated && user) {
      setFormData(prev => ({
        ...prev,
        name: user.name || '',
        email: user.email || ''
      }));
    }
  }, [isAuthenticated, user]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const validateForm = () => {
    const newErrors = {};
    
    if (!formData.name.trim()) {
      newErrors.name = 'Full name is required';
    }
    
    if (!formData.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Please enter a valid email';
    }
    
    if (!formData.subject.trim()) {
      newErrors.subject = 'Subject is required';
    }
    
    if (!formData.message.trim()) {
      newErrors.message = 'Message is required';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }
    
    setIsLoading(true);
    
    try {
      const headers = {
        'Content-Type': 'application/json',
      };
      
      if (isAuthenticated && localStorage.getItem('accessToken')) {
        headers['Authorization'] = `Bearer ${localStorage.getItem('accessToken')}`;
      }
      
      const response = await fetch('http://localhost:8000/api/contact/', {
        method: 'POST',
        headers,
        body: JSON.stringify(formData)
      });
      
      
      const data = await response.json();
      
      if (data.success) {
        setShowSuccess(true);
        setFormData({
          name: isAuthenticated && user ? (user.name || '') : '',
          email: isAuthenticated && user ? (user.email || '') : '',
          subject: '',
          message: ''
        });
        
        // Hide success message after 5 seconds
        setTimeout(() => setShowSuccess(false), 5000);
      } else {
        setErrors({ global: data.message || 'Failed to send message. Please try again.' });
      }
    } catch (error) {
      console.error('Error sending message:', error);
      setErrors({ global: 'Network error. Please check your connection and try again.' });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main id="contact" className="relative pt-24 pb-24 bg-gray-100 min-h-screen">
      <Link to="/" className="absolute top-6 left-6 inline-flex items-center text-gray-700 hover:text-black transition-colors">
        <span className="mr-2">←</span> Back to Home
      </Link>
      <div className="max-w-2xl mx-auto px-6">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }} className="text-center mb-8">
          <h1 className="text-4xl text-gray-900 mb-2">Contact Us</h1>
          <p className="text-gray-700">Get in touch with our team for any questions or support.</p>
        </motion.div>
        
        {showSuccess && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg text-green-700 text-center"
          >
            <div className="flex items-center justify-center space-x-2">
              <CheckCircle className="w-5 h-5 text-green-500" />
              <p className="font-medium">Thank You For Your Feedback!</p>
            </div>
          </motion.div>
        )}

        {errors.global && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-center"
          >
            <p className="font-medium">{errors.global}</p>
          </motion.div>
        )}

        <motion.form 
          initial={{ opacity: 0, scale: 0.95 }} 
          animate={{ opacity: 1, scale: 1 }} 
          transition={{ delay: 0.2, duration: 0.5 }} 
          onSubmit={handleSubmit}
          className="bg-white/90 backdrop-blur-sm rounded-3xl p-8 border border-gray-200/60 shadow-lg"
        >
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <div>
              <label htmlFor="name" className="block text-sm text-gray-700 mb-2">Full Name</label>
              <input 
                id="name" 
                name="name" 
                type="text" 
                value={formData.name}
                onChange={handleChange}
                className={`w-full px-4 py-3 rounded-xl border focus:ring-2 focus:ring-gray-800 focus:border-transparent transition-all duration-200 ${
                  errors.name ? 'border-red-300 focus:ring-red-500' : 'border-gray-300'
                }`}
                placeholder="Enter your full name here" 
                required 
                disabled={isLoading}
              />
              {errors.name && (
                <motion.p 
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="mt-1 text-sm text-red-600"
                >
                  {errors.name}
                </motion.p>
              )}
            </div>
            <div>
              <label htmlFor="email" className="block text-sm text-gray-700 mb-2">Email</label>
              <input 
                id="email" 
                name="email" 
                type="email" 
                value={formData.email}
                onChange={handleChange}
                className={`w-full px-4 py-3 rounded-xl border focus:ring-2 focus:ring-gray-800 focus:border-transparent transition-all duration-200 ${
                  errors.email ? 'border-red-300 focus:ring-red-500' : 'border-gray-300'
                }`}
                placeholder="Enter your email address here" 
                required 
                disabled={isLoading}
              />
              {errors.email && (
                <motion.p 
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="mt-1 text-sm text-red-600"
                >
                  {errors.email}
                </motion.p>
              )}
            </div>
            <div className="md:col-span-2">
              <label htmlFor="subject" className="block text-sm text-gray-700 mb-2">Subject</label>
              <input 
                id="subject" 
                name="subject" 
                type="text" 
                value={formData.subject}
                onChange={handleChange}
                className={`w-full px-4 py-3 rounded-xl border focus:ring-2 focus:ring-gray-800 focus:border-transparent transition-all duration-200 ${
                  errors.subject ? 'border-red-300 focus:ring-red-500' : 'border-gray-300'
                }`}
                placeholder="Enter the subject of your message here" 
                required 
                disabled={isLoading}
              />
              {errors.subject && (
                <motion.p 
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="mt-1 text-sm text-red-600"
                >
                  {errors.subject}
                </motion.p>
              )}
            </div>
            <div className="md:col-span-2">
              <label htmlFor="message" className="block text-sm text-gray-700 mb-2">Message</label>
              <textarea 
                id="message" 
                name="message" 
                rows="5" 
                value={formData.message}
                onChange={handleChange}
                className={`w-full px-4 py-3 rounded-xl border focus:ring-2 focus:ring-gray-800 focus:border-transparent transition-all duration-200 ${
                  errors.message ? 'border-red-300 focus:ring-red-500' : 'border-gray-300'
                }`}
                placeholder="Enter your detailed message here..." 
                required 
                disabled={isLoading}
              />
              {errors.message && (
                <motion.p 
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="mt-1 text-sm text-red-600"
                >
                  {errors.message}
                </motion.p>
              )}
            </div>
          </div>
          <motion.button 
            type="submit" 
            disabled={isLoading}
            className={`mt-6 w-full px-4 py-3 bg-black text-white rounded-full transition-all duration-200 ${
              isLoading 
                ? 'opacity-50 cursor-not-allowed' 
                : 'hover:scale-105 hover:shadow-xl hover:shadow-blue-500/25'
            }`} 
            whileHover={!isLoading ? { scale: 1.02 } : {}}
            whileTap={!isLoading ? { scale: 0.98 } : {}}
          >
            {isLoading ? 'Sending...' : 'Send Message'}
          </motion.button>
        </motion.form>
      </div>
    </main>
  );
};

export default ContactPage;
