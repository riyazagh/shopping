import type { Product } from "../types";

interface ProductCardProps {
  product: Product;
  disabled?: boolean;
}

export function ProductCard({ product, disabled }: ProductCardProps) {
  const minPrice = parseFloat(product.price_range.min);
  const maxPrice = parseFloat(product.price_range.max);
  const price =
    minPrice === maxPrice ? `${maxPrice}` : `${minPrice} - ${maxPrice}`;

  const handleClick = () => {
    if (disabled) return;

    const slug = product.title
      .toLowerCase()
      .replace(/'/g, "")
      .replace(/&/g, "")
      .replace(/\+/g, "")
      .replace(/\s+/g, "-")
      .replace(/\./g, "-")
      .replace(/^-+|-+$/g, "")
      .replace(/-{2,}/g, "-");

    window.location.href = `/products/${slug}`;
  };

  return (
    <div
      class={`card card-side bg-base-100 border border-base-300 shadow-sm mt-2 cursor-pointer hover:shadow-md transition-shadow ${
        disabled ? "opacity-50 cursor-not-allowed" : ""
      }`}
      onClick={handleClick}
    >
      <figure class="w-16 h-16 shrink-0">
        <img
          src={product.image_url}
          alt={product.title}
          class="w-full h-full object-cover"
        />
      </figure>
      <div class="card-body p-2">
        <h3 class="card-title text-sm">{product.title}</h3>
        <p class="text-sm font-medium">
          {price} {product.price_range.currency}
        </p>
      </div>
    </div>
  );
}
