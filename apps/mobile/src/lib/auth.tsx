import type { Session } from '@supabase/supabase-js';
import { createContext, useContext, useEffect, useState, type PropsWithChildren } from 'react';

import { supabase } from '@/lib/supabase';

interface AuthState {
  /** False until the stored session has been read. */
  ready: boolean;
  /** True when a user is signed in, or always in dev mode. */
  signedIn: boolean;
  session: Session | null;
}

const AuthContext = createContext<AuthState>({ ready: false, signedIn: false, session: null });

export function AuthProvider({ children }: PropsWithChildren) {
  const [state, setState] = useState<AuthState>(
    supabase ? { ready: false, signedIn: false, session: null } : { ready: true, signedIn: true, session: null },
  );

  useEffect(() => {
    if (!supabase) return;
    supabase.auth.getSession().then(({ data }) =>
      setState({ ready: true, signedIn: !!data.session, session: data.session }),
    );
    const { data } = supabase.auth.onAuthStateChange((_event, session) =>
      setState({ ready: true, signedIn: !!session, session }),
    );
    return () => data.subscription.unsubscribe();
  }, []);

  return <AuthContext.Provider value={state}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
