// hooks/useModuleData.js
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { getModule, getModuleContents } from '../../../api';

export const useModuleData = (moduleId) => {
  const queryClient = useQueryClient();

  const {
    data: module,
    isLoading: isModuleLoading,
    error: moduleError,
  } = useQuery({
    queryKey: ['module', moduleId],
    queryFn: () => getModule(moduleId),
    retry: (failureCount, error) => error.response?.status !== 403 && failureCount < 3,
  });

  const {
    data: contents,
    isLoading: isContentsLoading,
    error: contentsError,
  } = useQuery({
    queryKey: ['moduleContents', moduleId],
    queryFn: () => getModuleContents(moduleId),
    retry: (failureCount, error) => error.response?.status !== 403 && failureCount < 3,
    enabled: !!module && !moduleError,
  });

  return {
    module,
    isModuleLoading,
    moduleError,
    contents,
    isContentsLoading,
    contentsError,
    queryClient,
  };
};

export default useModuleData;
