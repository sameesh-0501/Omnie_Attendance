import type { AuthUser } from "@/types";
import type { NextAuthOptions, User } from "next-auth";
import CredentialsProvider from "next-auth/providers/credentials";

import { apiClient } from "./axios";

interface LoginCredentials {
  email: string;
  password: string;
}

interface LoginResponse {
  user: AuthUser;
}

async function authenticate(credentials: LoginCredentials): Promise<AuthUser | null> {
  try {
    const { data } = await apiClient.post<LoginResponse>("/auth/login", credentials);
    return data.user;
  } catch {
    const demoEmail = process.env.ADMIN_EMAIL;
    const demoPassword = process.env.ADMIN_PASSWORD;

    if (
      credentials.email.toLowerCase() === demoEmail?.toLowerCase() &&
      credentials.password === demoPassword
    ) {
      return {
        id: "admin-1",
        name: "Attendance Admin",
        email: demoEmail ?? credentials.email,
        role: "admin"
      };
    }

    return null;
  }
}

export const authOptions: NextAuthOptions = {
  session: {
    strategy: "jwt"
  },
  pages: {
    signIn: "/administrator/login"
  },
  providers: [
    CredentialsProvider({
      name: "Credentials",
      credentials: {
        email: {
          label: "Email",
          type: "email"
        },
        password: {
          label: "Password",
          type: "password"
        }
      },
      async authorize(credentials): Promise<User | null> {
        if (!credentials?.email || !credentials.password) {
          return null;
        }

        const user = await authenticate({
          email: credentials.email,
          password: credentials.password
        });

        return user;
      }
    })
  ],
  callbacks: {
    async jwt({ token, user }) {
      if (user) {
        token.id = user.id;
        token.role = user.role;
      }

      return token;
    },
    async session({ session, token }) {
      if (session.user) {
        session.user.id = token.id ?? "";
        session.user.role = token.role ?? "admin";
      }

      return session;
    }
  }
};
