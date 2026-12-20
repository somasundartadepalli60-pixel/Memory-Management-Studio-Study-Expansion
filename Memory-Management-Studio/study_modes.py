from study.mode import Mode,factor,target,extract
from engine import simulate,config

specs={
 'allocation':(('allocated','released','failed','compactions','moved','used','free','largest_hole','fragmentation'),
               (factor('/strategy','first','best','worst','next'),factor('/compact',False,True)),
               (target('failed','max',10),)),
 'paging':(('hits','faults','evictions','writebacks','hit_rate'),
           (factor('/strategy','fifo','lru','optimal','clock'),factor('/frames',3,6)),
           (target('hit_rate','min',60),)),
 'gc':(('allocated','failed','collections','reclaimed','moved','promoted','used','free','fragmentation','garbage'),
       (factor('/strategy','sweep','compact','generational'),factor('/interval',4,8)),
       (target('failed','max',15),)),
}
MODES={name:Mode({'allocation':'Allocation','paging':'Page replacement','gc':'Garbage collection'}[name],
                 simulate,extract(keys,'summary'),keys,config({'mode':name}),factors,objectives)
       for name,(keys,factors,objectives) in specs.items()}
