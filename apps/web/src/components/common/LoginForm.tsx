"use client";

import type { FormikHelpers } from "formik";

import { Form, Formik } from "formik";
import { signIn } from "next-auth/react";
import { useRouter } from "next/navigation";
import { useState } from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Container,
  Stack,
  TextField,
  Typography
} from "@mui/material";
import * as Yup from "yup";

interface LoginFormValues {
  email: string;
  password: string;
}

const loginSchema = Yup.object({
  email: Yup.string().email("Enter a valid email address").required("Email is required"),
  password: Yup.string().min(8, "Password must be at least 8 characters").required("Password is required")
});

export interface LoginFormProps {
  title: string;
  subtitle: string;
}

export function LoginForm({ title, subtitle }: LoginFormProps) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const initialValues: LoginFormValues = {
    email: "",
    password: ""
  };

  const handleSubmit = async (
    values: LoginFormValues,
    helpers: FormikHelpers<LoginFormValues>
  ): Promise<void> => {
    setError(null);

    const result = await signIn("credentials", {
      email: values.email,
      password: values.password,
      redirect: false
    });

    if (result?.error) {
      setError("Invalid credentials. Please try again.");
      helpers.setSubmitting(false);
      return;
    }

    helpers.setSubmitting(false);
    router.push("/administrator/secure/dashboard");
  };

  return (
    <Container maxWidth="sm" sx={{ py: 10 }}>
      <Card elevation={0} sx={{ border: 1, borderColor: "divider" }}>
        <CardContent sx={{ p: { xs: 3, md: 5 } }}>
          <Formik<LoginFormValues>
            initialValues={initialValues}
            validationSchema={loginSchema}
            onSubmit={handleSubmit}
          >
            {({ values, errors, touched, handleChange, handleBlur, isSubmitting }) => (
              <Form>
                <Stack spacing={3} component="div">
                  <Box>
                    <Typography variant="h3" component="h1" gutterBottom>
                      {title}
                    </Typography>
                    <Typography variant="body1" color="text.secondary">
                      {subtitle}
                    </Typography>
                  </Box>

                  {error ? <Alert severity="error">{error}</Alert> : null}

                  <TextField
                    name="email"
                    label="Email"
                    type="email"
                    value={values.email}
                    onChange={handleChange}
                    onBlur={handleBlur}
                    error={Boolean(touched.email && errors.email)}
                    helperText={touched.email ? errors.email : undefined}
                    fullWidth
                  />

                  <TextField
                    name="password"
                    label="Password"
                    type="password"
                    value={values.password}
                    onChange={handleChange}
                    onBlur={handleBlur}
                    error={Boolean(touched.password && errors.password)}
                    helperText={touched.password ? errors.password : undefined}
                    fullWidth
                  />

                  <Button type="submit" variant="contained" size="large" disabled={isSubmitting}>
                    Sign in
                  </Button>
                </Stack>
              </Form>
            )}
          </Formik>
        </CardContent>
      </Card>
    </Container>
  );
}
