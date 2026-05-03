import Link from "next/link";

export default function Home() {
  return (
    <div>
      <h1>WB Creator Analytics</h1>
      <p>Веб-админка для менеджеров.</p>
      <Link href="/login">Вход</Link>
    </div>
  );
}
