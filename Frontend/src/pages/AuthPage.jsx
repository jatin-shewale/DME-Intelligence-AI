import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import toast from 'react-hot-toast'
import { FolderHeart, ArrowLeft } from 'lucide-react'
import api from '../services/api'
import { useAuthStore } from '../store/authStore'
import { Button } from '../components/ui'

const loginSchema = z.object({
  email: z.email('Enter a valid email'),
  password: z.string().min(8, 'Password is required'),
})

const registerSchema = z.object({
  organization_name: z.string().min(2, 'Organization name is required'),
  organization_slug: z.string().regex(/^[a-z0-9-]+$/, 'Use lowercase letters, numbers and hyphens'),
  full_name: z.string().min(2, 'Full name is required'),
  email: z.email('Enter a valid email'),
  password: z.string().min(12, 'Use at least 12 characters'),
})

export default function AuthPage({ mode = 'login' }) {
  const navigate = useNavigate()
  const setSession = useAuthStore((state) => state.setSession)
  const [serverError, setServerError] = useState('')
  const isLogin = mode === 'login'
  const schema = isLogin ? loginSchema : registerSchema
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm({ resolver: zodResolver(schema) })

  const onSubmit = async (values) => {
    setServerError('')
    try {
      if (isLogin) {
        const response = await api.post('/api/v1/auth/login', values)
        const me = await api.get('/api/v1/auth/me', {
          headers: { Authorization: `Bearer ${response.data.access_token}` },
        })
        setSession(response.data.access_token, response.data.refresh_token, me.data)
        toast.success('Signed in')
        navigate('/app')
      } else {
        await api.post('/api/v1/auth/register', values)
        const response = await api.post('/api/v1/auth/login', { email: values.email, password: values.password })
        const me = await api.get('/api/v1/auth/me', {
          headers: { Authorization: `Bearer ${response.data.access_token}` },
        })
        setSession(response.data.access_token, response.data.refresh_token, me.data)
        toast.success('Workspace created')
        navigate('/app')
      }
    } catch (error) {
      const message = error.response?.data?.detail || 'Authentication failed'
      setServerError(typeof message === 'string' ? message : 'Authentication failed')
    }
  }

  return (
    <div className="auth-page">
      <Link to="/" className="auth-back"><ArrowLeft size={16} /> Back to website</Link>
      <div className="auth-panel">
        <Link to="/" className="brand auth-brand"><span className="brand-mark"><FolderHeart size={19} /></span><span>DME <b>Intelligence AI</b></span></Link>
        <div className="auth-heading">
          <h1>{isLogin ? 'Welcome back' : 'Create your workspace'}</h1>
          <p>{isLogin ? 'Sign in to your DME workspace.' : 'Create an organization and its first administrator account.'}</p>
        </div>
        {serverError && <div className="form-error">{serverError}</div>}
        <form onSubmit={handleSubmit(onSubmit)} className="auth-form">
          {!isLogin && (
            <>
              <label>Organization name<input {...register('organization_name')} placeholder="Example DME Solutions" /></label>
              {errors.organization_name && <small className="field-error">{errors.organization_name.message}</small>}
              <label>Organization slug<input {...register('organization_slug')} placeholder="example-dme" /></label>
              {errors.organization_slug && <small className="field-error">{errors.organization_slug.message}</small>}
              <label>Full name<input {...register('full_name')} placeholder="Jordan Example" /></label>
              {errors.full_name && <small className="field-error">{errors.full_name.message}</small>}
            </>
          )}
          <label>Email<input type="email" {...register('email')} placeholder="name@organization.com" /></label>
          {errors.email && <small className="field-error">{errors.email.message}</small>}
          <label>Password<input type="password" {...register('password')} placeholder={isLogin ? 'Enter password' : 'At least 12 characters'} /></label>
          {errors.password && <small className="field-error">{errors.password.message}</small>}
          {isLogin && <div className="auth-options"><label><input type="checkbox" /> Remember me</label><button type="button" onClick={() => toast('Password reset is not configured by the local backend.')}>Forgot password?</button></div>}
          <Button type="submit" size="lg" loading={isSubmitting}>{isLogin ? 'Sign in' : 'Create workspace'}</Button>
        </form>
        <p className="auth-switch">{isLogin ? 'New to DME Intelligence?' : 'Already have a workspace?'}{' '}<Link to={isLogin ? '/register' : '/login'}>{isLogin ? 'Create account' : 'Sign in'}</Link></p>
      </div>
    </div>
  )
}
