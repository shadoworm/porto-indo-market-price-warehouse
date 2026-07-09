select *
from {{ ref('stg_market_prices') }}
where price_idr < 100
   or price_idr > 1000000
