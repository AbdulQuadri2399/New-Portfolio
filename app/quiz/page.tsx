import QuizBoard from "../../components/boards/QuizBoard";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Are you rational? · Abdulquadri Odeshina" };

export default function Page() {
  return <QuizBoard />;
}
