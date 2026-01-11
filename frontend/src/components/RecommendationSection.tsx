import { Product } from '../types/product';
import { ProductCard } from './ProductCard';
import { Carousel, CarouselContent, CarouselItem, CarouselNext, CarouselPrevious } from './ui/carousel';

interface RecommendationSectionProps {
  products: Product[];
  title: string;
  onProductClick: (product: Product) => void;
  onAddToCart: (product: Product) => void;
  onToggleFavorite?: (product: Product) => void;
  favorites?: Product[];
  layout?: 'horizontal' | 'vertical';
  viewedProducts?: Set<string>;
}

export function RecommendationSection({
  products,
  title,
  onProductClick,
  onAddToCart,
  onToggleFavorite,
  favorites = [],
  layout = 'vertical',
  viewedProducts = new Set(),
}: RecommendationSectionProps) {
  if (products.length === 0) {
    return null;
  }

  return (
    <div className="mt-12">
      <h2 className="mb-6">{title}</h2>
      {layout === 'horizontal' ? (
        <Carousel
          opts={{
            align: "start",
          }}
          className="w-full"
        >
          <CarouselContent>
            {products.map((product) => (
              <CarouselItem key={product.id} className="basis-1/3 md:basis-1/4 lg:basis-1/6 xl:basis-1/7">
                <div className="p-1">
                  <ProductCard
                    product={product}
                    onProductClick={onProductClick}
                    onAddToCart={viewedProducts.has(product.id) ? onAddToCart : undefined}
                    onToggleFavorite={onToggleFavorite}
                    isFavorite={favorites.some(fav => fav.id === product.id)}
                    showAddToCart={viewedProducts.has(product.id)}
                    isCompact={true}
                  />
                </div>
              </CarouselItem>
            ))}
          </CarouselContent>
          <CarouselPrevious />
          <CarouselNext />
        </Carousel>
      ) : (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
          {products.map((product) => (
            <ProductCard
              key={product.id}
              product={product}
              onProductClick={onProductClick}
              onAddToCart={viewedProducts.has(product.id) ? onAddToCart : undefined}
              onToggleFavorite={onToggleFavorite}
              isFavorite={favorites.some(fav => fav.id === product.id)}
              showAddToCart={viewedProducts.has(product.id)}
            />
          ))}
        </div>
      )}
    </div>
  );
}
