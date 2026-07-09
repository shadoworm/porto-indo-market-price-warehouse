select
    current_timestamp() as checked_at,
    count(*) as row_count,
    count(distinct source) as source_count,
    count(distinct commodity_name) as commodity_count,
    count(distinct region_name) as region_count,
    min(observed_date) as min_observed_date,
    max(observed_date) as max_observed_date,
    sum(case when price_idr <= 0 then 1 else 0 end) as invalid_price_count
from {{ ref('stg_market_prices') }}
