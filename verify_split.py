"""CPU-only verification of the published, fixed manifest membership.
Usage: python verify_split.py [--metadata /path/to/clean_image_metadata.csv]
Without --metadata, uses the union of the released manifests (not raw images).
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

ROOT = Path(__file__).resolve().parent

def require(ok, message):
    if not ok:
        raise ValueError(message)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--metadata', type=Path, help='Optional original clean_image_metadata.csv')
    args = parser.parse_args()
    hashes = json.loads((ROOT / 'manifest_sha256.json').read_text())
    summary, dfs = [], {}
    expected = {'train': (28171,8376,10311), 'val': (5830,1795,2149), 'test': (5999,1795,2194)}
    fields = ['patient_id','body_part','study_id','filepath','md5','phash']
    dtype = {k:str for k in fields}
    for split, counts in expected.items():
        path = ROOT / f'{split}_patient_disjoint.csv'
        require(hashlib.sha256(path.read_bytes()).hexdigest() == hashes[split], f'{split}: manifest SHA-256 mismatch')
        df = pd.read_csv(path,dtype=dtype)
        require(not df[fields+['label']].isna().any().any(), f'{split}: missing audit fields')
        require(df.label.isin([0,1]).all(), f'{split}: invalid label')
        require(df.filepath.is_unique and df.md5.is_unique, f'{split}: duplicate path or MD5')
        study = df.groupby(['patient_id','body_part','study_id']).label.agg(['min','max'])
        require((study['min']==study['max']).all(), f'{split}: conflicting labels within study')
        require((len(df),df.patient_id.nunique(),len(study))==counts, f'{split}: unexpected counts')
        summary.append({'split':split,'images':len(df),'patients':df.patient_id.nunique(),'studies':len(study),'positive_studies':int((study['max']==1).sum()),'negative_studies':int((study['max']==0).sum())})
        dfs[split] = df
    overlap = []
    shared_phashes = set()
    for a,b in itertools.combinations(dfs,2):
        common = {k:len(set(dfs[a][k]) & set(dfs[b][k])) for k in ['patient_id','filepath','md5','phash']}
        require(all(common[k]==0 for k in ['patient_id','filepath','md5']), f'{a}/{b}: overlap')
        shared_phashes.update(set(dfs[a].phash)&set(dfs[b].phash))
        overlap.append({'split_a':a,'split_b':b,'shared_patient_ids':common['patient_id'],'shared_paths':common['filepath'],'shared_recorded_md5':common['md5'],'shared_recorded_phash':common['phash']})
    combined = pd.concat(dfs.values(),ignore_index=True)
    df = pd.read_csv(args.metadata,dtype=dtype) if args.metadata else combined
    require(len(df)==len(combined) and df.filepath.is_unique and set(df.filepath)==set(combined.filepath), 'Metadata membership differs from released manifests')
    keys=['filepath','patient_id','body_part','study_id','label','md5','phash']
    left=df[keys].sort_values('filepath').reset_index(drop=True)
    right=combined[keys].sort_values('filepath').reset_index(drop=True)
    require(left.equals(right),'Metadata fields differ from released manifests')
    tr, tmp = next(GroupShuffleSplit(n_splits=1,test_size=.30,random_state=42).split(df,groups=df.patient_id))
    temp = df.iloc[tmp]
    va, te = next(GroupShuffleSplit(n_splits=1,test_size=.50,random_state=42).split(temp,groups=temp.patient_id))
    replay = {'train':df.iloc[tr],'val':temp.iloc[va],'test':temp.iloc[te]}
    for split in dfs:
        require(set(replay[split].filepath)==set(dfs[split].filepath), f'{split}: split membership mismatch')
    report = {'verification_basis':'Original clean metadata supplied' if args.metadata else 'Union of the released manifests', 'manifest_sha256_matches_notebook11':True,'split_membership_reproduced':True,'counts':summary,'pairwise_overlap':overlap,'distinct_phash_values_shared_across_any_partitions':len(shared_phashes),'limitations':'MD5 and pHash are recorded metadata; raw image bytes not rehashed. Equal pHash is a screening flag, not proof of image identity. The default replay verifies membership from the released cleaned manifests, not the upstream cleaning of raw MURA images.'}
    print(json.dumps(report,indent=2))

if __name__ == '__main__':
    main()
