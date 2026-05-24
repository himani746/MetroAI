import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { Modal } from '@/components/ui/Modal';
import { Button } from '@/components/ui/Button';
import { authService } from '@/services/auth.service';
import { useAuthStore } from '@/store/useAuthStore';
import { cn } from '@/utils/cn';

interface LoginModalProps {
  open: boolean;
  onClose: () => void;
}

export function LoginModal({ open, onClose }: LoginModalProps) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errorMsg, setErrorMsg] = useState('');
  const { setAuth } = useAuthStore();

  const { mutate, isPending } = useMutation({
    mutationFn: authService.login,
    onSuccess: (data) => {
      setAuth(data.access_token, data.role);
      onClose();
      setEmail('');
      setPassword('');
      setErrorMsg('');
    },
    onError: (err: Error) => {
      setErrorMsg(err.message || 'Invalid credentials.');
    },
  });

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setErrorMsg('');
    mutate({ email, password });
  }

  return (
    <Modal open={open} onClose={onClose} title="System Authorization">
      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        <div className="flex flex-col gap-1.5">
          <label className="data-label" htmlFor="email">Admin Email</label>
          <input
            id="email"
            type="email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="admin@kochimetro.in"
            required
            className={cn(
              'w-full px-3 py-2.5 rounded-xl text-sm',
              'bg-surface-base border border-surface-border',
              'text-ink-primary placeholder:text-ink-muted',
              'focus:outline-none focus:border-brand transition-colors'
            )}
          />
        </div>

        <div className="flex flex-col gap-1.5">
          <label className="data-label" htmlFor="password">Password</label>
          <input
            id="password"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            className={cn(
              'w-full px-3 py-2.5 rounded-xl text-sm',
              'bg-surface-base border border-surface-border',
              'text-ink-primary placeholder:text-ink-muted',
              'focus:outline-none focus:border-brand transition-colors'
            )}
          />
        </div>

        {errorMsg && (
          <p className="text-xs text-danger bg-danger/10 px-3 py-2 rounded-lg">
            {errorMsg}
          </p>
        )}

        <Button type="submit" fullWidth loading={isPending} className="mt-1">
          Sign In
        </Button>

        <p className="text-center text-2xs text-ink-muted">
          Demo: admin@kochimetro.in / admin123
        </p>
      </form>
    </Modal>
  );
}
