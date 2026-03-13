/**
 * Home page — redirects to dashboard if logged in, else to login.
 */
import { useEffect } from "react";
import { useRouter } from "next/router";

export default function Home() {
  const router = useRouter();
  useEffect(() => {
    const token = localStorage.getItem("echolog_token");
    router.replace(token ? "/dashboard" : "/login");
  }, [router]);
  return null;
}
