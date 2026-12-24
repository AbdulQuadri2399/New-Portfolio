import StackBoard from "../../components/boards/StackBoard";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "My stack · Abdulquadri Odeshina" };

export default function Page() {
  return <StackBoard />;
}
