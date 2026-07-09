select
    {{ surrogate_key(["source"]) }} as source_key,
    source,
    case
        when source = 'bapanas_producer_national' then 'Producer'
        else 'Consumer'
    end as source_layer,
    case
        when source = 'bapanas_national' then 'Badan Pangan Nasional'
        when source = 'bapanas_producer_national' then 'Badan Pangan Nasional - Produsen'
        when source = 'pihps' then 'Bank Indonesia PIHPS'
        when source = 'sp2kp' then 'Kemendag SP2KP'
        else initcap(source)
    end as source_label
from {{ ref('stg_market_prices') }}
group by 1, 2, 3, 4
