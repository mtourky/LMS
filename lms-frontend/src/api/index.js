import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token && !(config.isProtected === false)) {
    config.headers.Authorization = `Bearer ${token}`;
  } else {
    delete config.headers.Authorization;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      try {
        const refreshToken = localStorage.getItem('refresh_token');
        const response = await axios.post('http://localhost:8000/api/token/refresh/', {
          refresh: refreshToken,
        });
        const { access } = response.data;
        localStorage.setItem('access_token', access);
        if (originalRequest.isProtected !== false) {
          originalRequest.headers.Authorization = `Bearer ${access}`;
        }
        return api(originalRequest);
      } catch (refreshError) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        if (originalRequest.isProtected !== false && originalRequest.url !== '/token/') {
          window.location.href = '/login';
        }
      }
    }
    return Promise.reject(error);
  },
);

export const login = (credentials) => api.post('/token/', credentials).then((res) => res.data);
export const register = (userData) => api.post('/users/', userData, { isProtected: false }).then((res) => res.data);

export const getCourses = () => api.get('/courses/', { isProtected: undefined }).then((res) => res.data);

export const getCourse = (id) => api.get(`/courses/${id}/`, { isProtected: undefined }).then((res) => res.data);

export const getContent = (id) => api.get(`/contents/${id}/`, { isProtected: undefined }).then((res) => res.data);

export const getModules = (courseId) => api.get(`/courses/${courseId}/modules/`, { isProtected: undefined }).then((res) => res.data);

export const getModule = (moduleId) => api.get(`/modules/${moduleId}/`, { isProtected: undefined }).then((res) => res.data);

export const getModuleContents = (moduleId) =>
  api.get(`/modules/${moduleId}/contents/`, { isProtected: undefined }).then((res) => res.data);

export const getContentToken = (contentId) => api.get(`/contents/${contentId}/token/`, { isProtected: true }).then((res) => res.data);

export const enrollCourse = (courseId) => api.post(`/courses/${courseId}/enroll/`, {}, { isProtected: true }).then((res) => res.data);

export default api;
